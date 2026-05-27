import os
from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

# Specify local payh where Vector DB will be physically stored
# Vector DB가 물리적으로 저장될 로컬 경로 지정
CHROMA_DB_DIR = "./chroma_db"
EMBEDDING_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def initialize_vector_db():
    """
    Vector DB build function that auto-detects file extension (TXT or PDF)
    폴더 내 파일 확장자를 감지하여 TXT 또는 PDF를 자동으로 처리하는 Vector DB 빌드 함수
    """
    txt_path = "./docs/company_policy.txt"
    pdf_path = "./docs/company_policy.pdf"

    # Dynamically select loader based on file existence
    # 파일 확장자에 따라 동적으로 로더 선택 (확장성 확보)
    if os.path.exists(pdf_path):
        print("[RAG] PDF 문서를 감지했습니다. PDF 로더를 가동합니다.")

        loader = PyPDFLoader(pdf_path)
    elif os.path.exists(txt_path):
        print("[RAG] 텍스트 문서를 감지했습니다. 텍스트 로더를 가동합니다.")

        loader = TextLoader(txt_path, encoding="utf-8")
    else:
        print("[RAG 에러] docs 폴더에 .txt 또는 .pdf 파일이 없습니다!")

        return None

    try:
        documents = loader.load()
        # 문서 분할 (Chunking)
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=400,
            chunk_overlap=50,  # Overlap 50 chars to prevent context loss / 문맥 단절 방지를 위해 50글자씩 겹치게 설정
        )
        chunks = text_splitter.split_documents(documents)

        print(
            f"[RAG] Split into {len(chunks)} chunks. / 문서를 {len(chunks)}개의 청크(Chunk)로 분할 완료."
        )

        # 3. Set up Embedding Model (Using lightweight multilingual model)
        # 3. 임베딩 모델 설정 (다국어 지원 경량 모델 사용)
        # BAAI의 bge-m3 모델이 중국어/한국어 성능이 압도적이나, 빠른 실습을 위해 경량 다국어 모델 사용
        embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)
        # 4. Save vector data to ChromaDB
        # 4. ChromaDB에 벡터 데이터 저장
        vectorstore = Chroma.from_documents(
            documents=chunks, embedding=embeddings, persist_directory=CHROMA_DB_DIR
        )

        print(
            "[RAG Vector DB] ChromaDB build and save complete! / ChromaDB 구축 및 저장 완료!"
        )

        return vectorstore
    except Exception as e:
        print(f"[RAG 빌드 실패] PDF 파싱 중 치명적 에러 발생: {str(e)}")

        return None


def get_retriever():
    """
    Returns a retriever to search the DB when user questions come in from backend (main.py)
    백엔드(main.py)에서 사용자 질문이 들어올 때 DB를 검색할 수 있게 해주는 검색기 반환
    """
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)

    # ChromaDB 로드 시 발생할 수 있는 결함 예외 처리
    try:
        vectorstore = Chroma(
            persist_directory=CHROMA_DB_DIR, embedding_function=embeddings
        )

        # Set to fetch the top 2 most similar contents (k=2)
        # 가장 유사도(Similarity)가 높은 내용 2개(k=2)를 뽑아오도록 설정
        return vectorstore.as_retriever(search_kwargs={"k": 2})
    except Exception as e:
        print(f"[Vector DB 로드 실패] 검색기를 초기화할 수 없습니다: {str(e)}")

        return None


# 이 파일을 단독으로 실행했을 때만 DB를 구축하도록 설정
if __name__ == "__main__":
    initialize_vector_db()
