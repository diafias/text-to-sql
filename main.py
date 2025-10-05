"""Main application entry point."""
from settings import Config
from pdf_processor import PDFProcessors
from tables_process import TablesDescriptor
from vector_store import VectorStoreManager
from claude_batch_rag import ClaudeBatchRAG


def main():
    """Main application workflow."""
    # Validate and setup configuration
    print("Loading configuration...")
    Config.validate()
    Config.setup_environment()
    
    # Step 1: Process PDF
    print("\n=== Step 1: Processing PDF ===")
    pdf_processor = PDFProcessors(
        input_path=Config.INPUT_PDF,
        output_path=Config.OUTPUT_PDF,
        start_page=Config.PDF_START_PAGE
    )
    
    # Slice PDF
    pdf_processor.slice_pdf()
    
    # Extract tables and text
    tables_data, markdown_text, table_names = pdf_processor.extract_tables_and_text()
    
    # Save results
    pdf_processor.save_tables_to_csv(tables_data, Config.TABLES_DIR)
    pdf_processor.save_markdown(markdown_text, Config.OUTPUT_MARKDOWN)
    
    # Process table data
    processed_tables = pdf_processor.process_table_data(tables_data, table_names)
    
    print(f"\nExtracted {len(processed_tables)} tables")
    print(f"Found {len(table_names)} unique table names")
    
    # Step 2: Generate table descriptions
    print("\n=== Step 2: Generating Table Descriptions ===")
    descriptor = TablesDescriptor(
        api_key=Config.GOOGLE_API_KEY,
        model=Config.GEMINI_MODEL
    )
    
    table_chunks = descriptor.generate_descriptions(processed_tables)
    
    # Step 3: Setup vector stores
    print("\n=== Step 3: Setting up Vector Stores ===")
    vector_manager = VectorStoreManager(
        embedding_model=Config.EMBEDDING_MODEL,
        chunk_size=Config.CHUNK_SIZE,
        chunk_overlap=Config.CHUNK_OVERLAP
    )
    
    doc_retriever, table_retriever = vector_manager.setup_vectorstores(
        markdown_path=Config.OUTPUT_MARKDOWN,
        table_chunks=table_chunks
    )
    
    # Step 4: Setup Claude RAG
    print("\n=== Step 4: Setting up Claude Batch RAG ===")
    claude_rag = ClaudeBatchRAG(
        api_key=Config.ANTHROPIC_API_KEY,
        retriever_table=table_retriever,
        retriever_doc=doc_retriever,
        model=Config.CLAUDE_MODEL
    )
    
    # Step 5: Test with sample questions
    print("\n=== Step 5: Testing with Sample Questions ===")
    
    sample_questions = [
        "Cari transaksi pelanggan lengkap dengan nama partner yang menanganinya",
        "Hitung total amount per partnerId di tb_r_logpaydata",
        "Tampilkan semua log pembayaran berhasil beserta nama supplier yang terkait"
    ]
    
    print(f"\nProcessing {len(sample_questions)} questions...")
    answers = claude_rag.invoke(sample_questions)
    
    print("\n=== Results ===")
    print(answers)
    
    print("\n=== Process Completed Successfully ===")


if __name__ == "__main__":
    main()