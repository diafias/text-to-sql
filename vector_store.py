"""Vector store management using FAISS and HuggingFace embeddings."""
from typing import List, Tuple
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import FAISS
from langchain.schema import BaseRetriever

print("TablesDescriptor module loaded")
class VectorStoreManager:
    """Manage vector stores for documents and tables."""
    
    def __init__(
        self,
        embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
        chunk_size: int = 500,
        chunk_overlap: int = 50
    ):
        self.embedding_model = embedding_model
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.embeddings = HuggingFaceEmbeddings(model_name=embedding_model)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
        self.vectorstore_docs = None
        self.vectorstore_tables = None
    
    def load_and_split_markdown(self, markdown_path: str) -> List[str]:
        """Load and split markdown document into chunks."""
        with open(markdown_path, "r", encoding="utf-8") as f:
            doc_text = f.read()
        
        chunks = self.text_splitter.split_text(doc_text)
        print(f"Split markdown into {len(chunks)} chunks")
        return chunks
    
    def create_document_vectorstore(self, text_chunks: List[str]) -> FAISS:
        """Create FAISS vector store from text chunks."""
        self.vectorstore_docs = FAISS.from_texts(text_chunks, self.embeddings)
        print("Document vector store created successfully")
        return self.vectorstore_docs
    
    def create_table_vectorstore(self, table_chunks: List[str]) -> FAISS:
        """Create FAISS vector store from table chunks."""
        self.vectorstore_tables = FAISS.from_texts(table_chunks, self.embeddings)
        print("Table vector store created successfully")
        return self.vectorstore_tables
    
    def get_document_retriever(
        self,
        search_type: str = "mmr",
        k: int = 3,
        fetch_k: int = 10
    ) -> BaseRetriever:
        """Get retriever for document vector store."""
        if self.vectorstore_docs is None:
            raise ValueError("Document vector store not created yet")
        
        return self.vectorstore_docs.as_retriever(
            search_type=search_type,
            search_kwargs={"k": k, "fetch_k": fetch_k}
        )
    
    def get_table_retriever(
        self,
        search_type: str = "mmr",
        k: int = 3,
        fetch_k: int = 10
    ) -> BaseRetriever:
        """Get retriever for table vector store."""
        if self.vectorstore_tables is None:
            raise ValueError("Table vector store not created yet")
        
        return self.vectorstore_tables.as_retriever(
            search_type=search_type,
            search_kwargs={"k": k, "fetch_k": fetch_k}
        )
    
    def setup_vectorstores(
        self,
        markdown_path: str,
        table_chunks: List[str]
    ) -> Tuple[BaseRetriever, BaseRetriever]:
        """
        Setup both document and table vector stores.
        
        Returns:
            Tuple of (doc_retriever, table_retriever)
        """
        # Create document vectorstore
        text_chunks = self.load_and_split_markdown(markdown_path)
        self.create_document_vectorstore(text_chunks)
        
        # Create table vectorstore
        self.create_table_vectorstore(table_chunks)
        
        # Get retrievers
        doc_retriever = self.get_document_retriever()
        table_retriever = self.get_table_retriever()
        
        print("Vector stores setup completed")

        return doc_retriever, table_retriever