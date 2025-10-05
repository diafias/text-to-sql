"""Configuration management using environment variables."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
# load_dotenv()
load_dotenv(dotenv_path="C:/Users/Diah Afiah Safitri/Documents/DIAH/TEXT TO SQL/.env")

class Config:
    """Application configuration from environment variables."""
    
    # API Keys
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY")
    LANGCHAIN_TRACING_V2 = os.getenv("LANGCHAIN_TRACING_V2", "true")
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    
    # File Paths
    INPUT_PDF = os.getenv("INPUT_PDF", "TD.pdf")
    OUTPUT_PDF = os.getenv("OUTPUT_PDF", "TD_sliced.pdf")
    OUTPUT_MARKDOWN = os.getenv("OUTPUT_MARKDOWN", "output.md")
    TABLES_DIR = os.getenv("TABLES_DIR", "tables")
    
    # PDF Processing
    PDF_START_PAGE = int(os.getenv("PDF_START_PAGE", "10"))
    
    # Model Configuration
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")
    CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-4-1-20250805")
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    
    # Chunking Configuration
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "500"))
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))
    
    # Retriever Configuration
    DOC_RETRIEVER_K = int(os.getenv("DOC_RETRIEVER_K", "3"))
    DOC_RETRIEVER_FETCH_K = int(os.getenv("DOC_RETRIEVER_FETCH_K", "10"))
    TABLE_RETRIEVER_K = int(os.getenv("TABLE_RETRIEVER_K", "5"))
    TABLE_RETRIEVER_FETCH_K = int(os.getenv("TABLE_RETRIEVER_FETCH_K", "15"))
    
    @classmethod
    def validate(cls):
        """Validate required environment variables."""
        required_vars = [
            "OPENAI_API_KEY",
            "GROQ_API_KEY",
            "LANGCHAIN_API_KEY",
            "GOOGLE_API_KEY",
            "ANTHROPIC_API_KEY"
        ]
        
        missing_vars = [var for var in required_vars if not getattr(cls, var)]
        
        if missing_vars:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing_vars)}"
            )
    
    @classmethod
    def setup_environment(cls):
        """Setup environment variables for external libraries."""
        os.environ["OPENAI_API_KEY"] = cls.OPENAI_API_KEY
        os.environ["GROQ_API_KEY"] = cls.GROQ_API_KEY
        os.environ["LANGCHAIN_API_KEY"] = cls.LANGCHAIN_API_KEY
        os.environ["LANGCHAIN_TRACING_V2"] = cls.LANGCHAIN_TRACING_V2