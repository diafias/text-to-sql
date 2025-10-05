"""Table description generation using Gemini."""
from typing import List, Dict
import pandas as pd
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema.runnable import RunnableLambda
from operator import itemgetter

class TablesDescriptor:
    """Generate descriptions for database tables using Gemini."""
    
    def __init__(self, api_key: str, model: str = "gemini-2.5-flash-lite", temperature: float = 0.5):
        self.chat = ChatGoogleGenerativeAI(
            model=model,
            google_api_key=api_key,
            temperature=temperature
        )
        self._build_chain()
    
    def _build_chain(self):
        """Build the LangChain runnable chain."""
        self.chain = (
            RunnableLambda(self._make_prompt)
            | {
                "description": itemgetter("prompt") | self.chat | (lambda r: r.content),
                "table_name": itemgetter("table_name"),
                "data": itemgetter("data"),
            }
            | RunnableLambda(self._build_chunk)
        )
    
    def _make_prompt(self, table_dict: Dict) -> Dict:
        """Create prompt for table description."""
        table_name = table_dict.get("table_name", "unknown")
        df = table_dict.get("table", pd.DataFrame())
        
        columns = df.columns.tolist() if not df.empty else []
        all_values = df.values.flatten().tolist() if not df.empty else []
        
        prompt = f"""
        Buat deskripsi singkat 1 paragraf untuk tabel SQL berikut:

        Nama tabel: {table_name}
        Kolom: {', '.join(columns)}
        """
        
        return {
            "prompt": prompt,
            "table_name": table_name,
            "data": all_values
        }
    
    def _build_chunk(self, inputs: Dict) -> str:
        """Build the final chunk text."""
        return (
            f"Table: {inputs['table_name']}\n"
            f"Description: {inputs['description']}\n"
            f"Data: {inputs['data']}"
        )
    
    def generate_descriptions(self, tables_data: List[Dict]) -> List[str]:
        """
        Generate descriptions for all tables.
        
        Args:
            tables_data: List of table dictionaries
            
        Returns:
            List of formatted table chunks with descriptions
        """
        table_chunks = []
        
        for table_dict in tables_data:
            chunk = self.chain.invoke(table_dict)
            table_chunks.append(chunk)
        
        print(f"Generated descriptions for {len(table_chunks)} tables")
        return table_chunks