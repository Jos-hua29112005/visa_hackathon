"""
RAG Engine - Document ingestion, embedding, and retrieval for payment reports
"""

import os
import pandas as pd
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import hashlib
import json

class RAGEngine:
    def __init__(self, persist_directory: str = "./chroma_db"):
        """Initialize RAG engine with ChromaDB and embedding model"""
        self.persist_directory = persist_directory
        
        # Initialize ChromaDB
        self.chroma_client = chromadb.Client(Settings(
            anonymized_telemetry=False,
            allow_reset=True
        ))
        
        # Create or get collection
        self.collection = self.chroma_client.get_or_create_collection(
            name="payment_reports",
            metadata={"description": "Payment report documents for RAG"}
        )
        
        # Initialize embedding model
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Track ingested documents
        self.ingested_docs: Dict[str, Dict[str, Any]] = {}
        
    def _generate_doc_id(self, content: str) -> str:
        """Generate unique document ID from content hash"""
        return hashlib.md5(content.encode()).hexdigest()[:16]
    
    def _chunk_dataframe(self, df: pd.DataFrame, chunk_size: int = 10) -> List[Dict[str, Any]]:
        """Convert DataFrame rows into chunks for embedding"""
        chunks = []
        
        # Create summary chunk
        summary = self._create_df_summary(df)
        chunks.append({
            "content": summary,
            "type": "summary",
            "metadata": {"row_count": len(df), "columns": list(df.columns)}
        })
        
        # Create row-based chunks
        for i in range(0, len(df), chunk_size):
            chunk_df = df.iloc[i:i+chunk_size]
            chunk_text = self._df_chunk_to_text(chunk_df)
            chunks.append({
                "content": chunk_text,
                "type": "data",
                "metadata": {"start_row": i, "end_row": min(i+chunk_size, len(df))}
            })
        
        # Create column-based aggregations
        numeric_cols = df.select_dtypes(include=['number']).columns
        for col in numeric_cols:
            agg_text = f"Column '{col}' statistics: min={df[col].min()}, max={df[col].max()}, mean={df[col].mean():.2f}, sum={df[col].sum():.2f}"
            chunks.append({
                "content": agg_text,
                "type": "aggregation",
                "metadata": {"column": col}
            })
        
        return chunks
    
    def _create_df_summary(self, df: pd.DataFrame) -> str:
        """Create a text summary of the DataFrame"""
        summary_parts = [
            f"This report contains {len(df)} records with columns: {', '.join(df.columns)}.",
        ]
        
        # Identify report type based on columns
        if 'authorization_code' in df.columns:
            summary_parts.append("This is an Authorization Report tracking transaction approvals and declines.")
            if 'response_code' in df.columns:
                approved = len(df[df['response_code'] == '00'])
                declined = len(df[df['response_code'] != '00'])
                summary_parts.append(f"Total approved: {approved}, Total declined: {declined}, Approval rate: {approved/len(df)*100:.1f}%")
        
        elif 'settlement_id' in df.columns:
            summary_parts.append("This is a Settlement Report tracking batch settlements and fees.")
            if 'gross_amount' in df.columns:
                # Parse currency strings
                df_temp = df.copy()
                for col in ['gross_amount', 'net_amount', 'interchange_fee']:
                    if col in df_temp.columns:
                        df_temp[col] = df_temp[col].replace(r'[\$,]', '', regex=True).astype(float)
                total_gross = df_temp['gross_amount'].sum()
                total_net = df_temp['net_amount'].sum()
                summary_parts.append(f"Total gross amount: ${total_gross:,.2f}, Total net amount: ${total_net:,.2f}")
        
        elif 'clearing_id' in df.columns:
            summary_parts.append("This is a Clearing Report (TC33-style) for transaction reconciliation.")
        
        # Card scheme breakdown
        if 'card_scheme' in df.columns:
            scheme_counts = df['card_scheme'].value_counts().to_dict()
            summary_parts.append(f"Card scheme distribution: {scheme_counts}")
        
        return " ".join(summary_parts)
    
    def _df_chunk_to_text(self, df: pd.DataFrame) -> str:
        """Convert DataFrame chunk to readable text"""
        rows = []
        for _, row in df.iterrows():
            row_text = ", ".join([f"{col}: {val}" for col, val in row.items()])
            rows.append(row_text)
        return "\n".join(rows)
    
    async def ingest_document(self, filepath: str) -> Dict[str, Any]:
        """Ingest a document (CSV, Excel) into the vector store"""
        filename = os.path.basename(filepath)
        
        # Read file based on extension
        if filepath.endswith('.csv'):
            df = pd.read_csv(filepath)
        elif filepath.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(filepath)
        else:
            raise ValueError(f"Unsupported file format: {filepath}")
        
        # Create chunks
        chunks = self._chunk_dataframe(df)
        
        # Generate embeddings and store
        doc_ids = []
        for i, chunk in enumerate(chunks):
            doc_id = f"{filename}_{i}_{self._generate_doc_id(chunk['content'])}"
            
            # Generate embedding
            embedding = self.embedding_model.encode(chunk['content']).tolist()
            
            # Add to ChromaDB
            self.collection.add(
                ids=[doc_id],
                embeddings=[embedding],
                documents=[chunk['content']],
                metadatas=[{
                    "filename": filename,
                    "chunk_type": chunk['type'],
                    "filepath": filepath,
                    **chunk['metadata']
                }]
            )
            doc_ids.append(doc_id)
        
        # Track ingested document
        self.ingested_docs[filename] = {
            "filepath": filepath,
            "chunk_count": len(chunks),
            "row_count": len(df),
            "columns": list(df.columns)
        }
        
        return {
            "filename": filename,
            "chunks_created": len(chunks),
            "doc_ids": doc_ids
        }
    
    async def search(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search for relevant document chunks"""
        # Generate query embedding
        query_embedding = self.embedding_model.encode(query).tolist()
        
        # Search ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            include=["documents", "metadatas", "distances"]
        )
        
        # Format results
        formatted_results = []
        for i in range(len(results['ids'][0])):
            formatted_results.append({
                "id": results['ids'][0][i],
                "content": results['documents'][0][i],
                "metadata": results['metadatas'][0][i],
                "distance": results['distances'][0][i]
            })
        
        return formatted_results
    
    def get_context_for_query(self, query: str, n_results: int = 5) -> str:
        """Get formatted context string for LLM prompt"""
        import asyncio
        results = asyncio.get_event_loop().run_until_complete(self.search(query, n_results))
        
        context_parts = []
        for result in results:
            source = result['metadata'].get('filename', 'Unknown')
            chunk_type = result['metadata'].get('chunk_type', 'data')
            context_parts.append(f"[Source: {source}, Type: {chunk_type}]\n{result['content']}")
        
        return "\n\n---\n\n".join(context_parts)
    
    def get_ingested_documents(self) -> List[Dict[str, Any]]:
        """Get list of ingested documents"""
        return [
            {"filename": k, **v} 
            for k, v in self.ingested_docs.items()
        ]
