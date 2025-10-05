"""PDF processing utilities for extracting tables and text."""
import os
import re
from pathlib import Path
from typing import List, Dict, Tuple
import pandas as pd
import pdfplumber
from PyPDF2 import PdfReader, PdfWriter


class PDFProcessors:
    """Handle PDF slicing, table extraction, and text extraction."""
    
    def __init__(self, input_path: str, output_path: str, start_page: int = 10):
        self.input_path = input_path
        self.output_path = output_path
        self.start_page = start_page
        self.table_header_regex = re.compile(r"\d+(?:\.\d+)*\.\s+(tb_\w+)\b")
        self.table_caption_regex = re.compile(
            r"^Table\s+\d+\s+146\(Multibiller\)\s+-\s+ppobprod",
            re.IGNORECASE
        )
    
    def slice_pdf(self) -> str:
        """Slice PDF from start_page to end and save to output_path."""
        reader = PdfReader(self.input_path)
        writer = PdfWriter()
        total_pages = len(reader.pages)
        
        for i in range(self.start_page, total_pages):
            writer.add_page(reader.pages[i])
        
        with open(self.output_path, "wb") as f:
            writer.write(f)
        
        print(f"PDF sliced successfully: {self.output_path}")
        return self.output_path
    
    def extract_tables_and_text(self) -> Tuple[List[Dict], str, List[str]]:
        """
        Extract tables and non-table text from PDF.
        
        Returns:
            Tuple of (tables_data, markdown_text, table_names)
        """
        tables_data = []
        last_table = None
        last_header = None
        markdown_text = ""
        table_names = []
        written_headers = set()
        skip_lines = True
        
        with pdfplumber.open(self.output_path) as pdf:
            for page_idx, page in enumerate(pdf.pages):
                # Extract text
                page_text = page.extract_text()
                if page_text:
                    text_result, skip_lines = self._process_page_text(
                        page_text, table_names, written_headers, skip_lines
                    )
                    markdown_text += text_result
                
                # Extract tables
                extracted_tables = page.extract_tables()
                
                for tbl in extracted_tables:
                    if not tbl:
                        continue
                    
                    last_table, last_header = self._process_table(
                        tbl, page_idx, tables_data, last_table, last_header
                    )
        
        return tables_data, markdown_text, list(dict.fromkeys(table_names))
    
    def _process_page_text(
        self, 
        page_text: str, 
        table_names: List[str], 
        written_headers: set, 
        skip_lines: bool
    ) -> Tuple[str, bool]:
        """Process page text and extract non-table content."""
        result = ""
        
        for line in page_text.splitlines():
            # Check for table header
            header_match = self.table_header_regex.search(line)
            if header_match:
                table_name = header_match.group(1)
                table_names.append(table_name)
                if table_name not in written_headers:
                    written_headers.add(table_name)
                skip_lines = True
                continue
            
            # Skip lines within table
            if skip_lines:
                if self.table_caption_regex.search(line):
                    skip_lines = False
                continue
            
            # Skip figure captions
            if re.match(r"^Figure\s+\d+", line, re.IGNORECASE):
                continue
            
            # Remove hierarchical numbering
            clean_line = re.sub(r"^\d+(?:\.\d+)*\.?\s*", "", line).strip()
            result += clean_line + "\n"
        
        return result, skip_lines
    
    def _process_table(
        self,
        tbl: List[List],
        page_idx: int,
        tables_data: List[Dict],
        last_table: Dict,
        last_header: List
    ) -> Tuple[Dict, List]:
        """Process a single table extraction."""
        # Handle single-row tables (noise or headers)
        if len(tbl) == 1:
            return self._handle_single_row_table(
                tbl, page_idx, tables_data, last_table, last_header
            )
        
        # Handle normal tables
        first_row = tbl[0]
        rows = tbl[1:]
        
        # Check if first row is a header
        if any(first_row) and (last_header is None or first_row[0] == "No"):
            header = first_row
            df = pd.DataFrame(rows, columns=header)
            tables_data.append({
                "page_start": page_idx + 1,
                "page_end": page_idx + 1,
                "table": df
            })
            return tables_data[-1], header
        else:
            # Continuation of previous table
            if last_table is not None and last_header is not None:
                extra_df = pd.DataFrame(
                    [first_row] + rows if any(first_row) else rows,
                    columns=last_header
                )
                last_table["table"] = pd.concat(
                    [last_table["table"], extra_df],
                    ignore_index=True
                )
                last_table["page_end"] = page_idx + 1
            
            return last_table, last_header
    
    def _handle_single_row_table(
        self,
        tbl: List[List],
        page_idx: int,
        tables_data: List[Dict],
        last_table: Dict,
        last_header: List
    ) -> Tuple[Dict, List]:
        """Handle single-row table (noise or new header)."""
        first_cell = (tbl[0][0] or "").strip().lower()
        
        # New table header
        if first_cell == "no":
            header = tbl[0]
            df = pd.DataFrame(columns=header)
            tables_data.append({
                "page_start": page_idx + 1,
                "page_end": page_idx + 1,
                "table": df
            })
            return tables_data[-1], header
        
        # Noise - append to last table
        row_text = " ".join([c for c in tbl[0] if c and c.strip()])
        if row_text and last_table is not None:
            last_table["table"].iloc[-1, -1] += "\n" + row_text
            last_table["page_end"] = page_idx + 1
        
        return last_table, last_header
    
    def save_tables_to_csv(self, tables_data: List[Dict], output_dir: str):
        """Save extracted tables to CSV files."""
        os.makedirs(output_dir, exist_ok=True)
        
        for idx, tbl in enumerate(tables_data):
            table_path = os.path.join(
                output_dir,
                f"table_{idx+1}_page{tbl['page_start']}-{tbl['page_end']}.csv"
            )
            tbl["table"].to_csv(table_path, index=False)
            print(
                f"Table {idx+1} (pages {tbl['page_start']}-{tbl['page_end']}) "
                f"saved to {table_path}"
            )
    
    def save_markdown(self, markdown_text: str, output_path: str):
        """Save extracted text to markdown file."""
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(markdown_text)
        print(f"Text saved to {output_path}")
    
    def process_table_data(
        self,
        tables_data: List[Dict],
        table_names: List[str]
    ) -> List[Dict]:
        """Process table data to extract relevant columns."""
        processed_tables = []
        
        for idx, table_dict in enumerate(tables_data):
            name = table_names[idx] if idx < len(table_names) else None
            df = table_dict["table"]
            
            # Rename and filter columns
            df = df.rename(columns={"Attribute\nName": "Attribute Name"})
            
            if "Attribute Name" in df.columns:
                df = df[["Attribute Name"]]
            
            processed_tables.append({
                "table_name": name,
                "page_start": table_dict["page_start"],
                "page_end": table_dict["page_end"],
                "table": df
            })
        
        return processed_tables