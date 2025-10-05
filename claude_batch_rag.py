"""Claude Batch API RAG implementation."""
import time
import uuid
from typing import List, Union
import anthropic
from anthropic.types.beta.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.beta.messages.batch_create_params import Request
from langchain.schema import BaseRetriever


class ClaudeBatchRAG:
    """RAG implementation using Claude Batch API."""
    
    def __init__(
        self,
        api_key: str,
        retriever_doc: BaseRetriever,
        retriever_table: BaseRetriever,
        model: str = "claude-opus-4-1-20250805",
        max_tokens: int = 500,
        temperature: float = 0
    ):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model
        self.retriever_doc = retriever_doc
        self.retriever_table = retriever_table
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.system_prompt = (
            "Kamu adalah asisten SQL profesional yang sangat teliti. "
            "Tugasmu adalah menjawab pertanyaan user dengan menggunakan dan analisis "
            "**schema tabel** dan informasi tambahan yang diberikan seperti atribut tabel."
            "Output harus dalam format SQL yang valid saja tanpa penjelasan lebih lanjut."
        )
    
    def invoke(self, questions: Union[str, List[str]]) -> str:
        """
        Process questions using Claude Batch API with RAG.
        
        Args:
            questions: Single question string or list of questions
            
        Returns:
            Formatted string with all Q&A pairs
        """
        # Handle single question
        if isinstance(questions, str):
            questions = [questions]
        
        # Create batch requests
        batch_requests = self._create_batch_requests(questions)
        
        # Submit and wait for batch job
        batch_job = self._submit_batch_job(batch_requests)
        
        # Collect and format results
        return self._collect_results(batch_job, questions)
    
    def _create_batch_requests(self, questions: List[str]) -> List[Request]:
        """Create batch requests with retrieved context."""
        batch_requests = []
        
        for i, question in enumerate(questions):
            # Retrieve relevant context
            docs = self.retriever_doc.invoke(question) + \
                   self.retriever_table.invoke(question)
            context = "\n\n".join(doc.page_content for doc in docs)
            
            # Format message
            user_content = (
                f"Berikut adalah konteks yang relevan:\n{context}\n\n"
                f"Pertanyaan:\n{question}"
            )
            
            request = Request(
                custom_id=f"rag-request-{uuid.uuid4()}-{i}",
                params=MessageCreateParamsNonStreaming(
                    model=self.model,
                    messages=[{"role": "user", "content": user_content}],
                    system=[{"type": "text", "text": self.system_prompt}],
                    max_tokens=self.max_tokens,
                    temperature=self.temperature
                )
            )
            batch_requests.append(request)
        
        return batch_requests
    
    def _submit_batch_job(self, batch_requests: List[Request]):
        """Submit batch job and wait for completion."""
        batch_job = self.client.messages.batches.create(requests=batch_requests)
        print(f"Batch job created with ID: {batch_job.id}")
        
        # Wait for completion
        while batch_job.processing_status not in [
            "succeeded", "failed", "canceled", "ended", "completed"
        ]:
            time.sleep(20)
            print(f"Status: {batch_job.processing_status}")
            batch_job = self.client.messages.batches.retrieve(batch_job.id)
        
        print(f"Batch job completed with status: {batch_job.processing_status}")
        return batch_job
    
    def _collect_results(self, batch_job, questions: List[str]) -> str:
        """Collect and format batch job results."""
        results = []
        
        if batch_job.processing_status not in ["ended", "succeeded", "completed"]:
            return f"Batch job failed. Status: {batch_job.processing_status}"
        
        try:
            for result in self.client.beta.messages.batches.results(batch_job.id):
                if result.result.type == "succeeded":
                    message_body = result.result.message
                    final_content = message_body.content[0].text
                    
                    # Log token usage
                    print(f"Input tokens: {message_body.usage.input_tokens}")
                    print(f"Output tokens: {message_body.usage.output_tokens}")
                    
                    results.append(
                        f"Q: {questions[len(results)]}\n"
                        f"A: {final_content}\n"
                    )
                else:
                    error_info = result.result.error
                    results.append(f"Error: {error_info}")
            
            return "\n".join(results)
        
        except Exception as e:
            return f"Error processing results: {str(e)}"
    
    def set_system_prompt(self, prompt: str):
        """Update system prompt."""
        self.system_prompt = prompt