# from qdrant_client import models, QdrantClient
# from sentence_transformers import SentenceTransformer
# from constants import *
# from helper import *
# from fastembed.embedding import DefaultEmbedding
# from qdrant_client import QdrantClient
# from qdrant_client.http.models import VectorParams, Distance, PointStruct


# encoder = SentenceTransformer("all-MiniLM-L6-v2")

# client = QdrantClient(":memory:")

# extracted_data=load_pdf_file(data=DOCUMENT_PATH)
# filter_data = filter_to_minimal_docs(extracted_data)
# text_chunks=text_split(filter_data)

# embed_model = DefaultEmbedding(model_name="BAAI/bge-small-en-v1.5")

# # embeddings = download_hugging_face_embeddings()

# # print(text_chunks)

# text_chunks_list = []

# for i in text_chunks:
#     text_chunks_list.append(i.page_content)
#     # print(type(i.page_content))
#     # break

# embeddings = list(embed_model.embed(text_chunks_list))

# client = QdrantClient(host="localhost", port=6333)

# embedding_dim = len(embeddings[0])

# # client.create_collection(
# #     collection_name="parties_manifesto",
# #     vectors_config=models.VectorParams(
# #         size=encoder.get_sentence_embedding_dimension(),  # Vector size is defined by used model
# #         distance=models.Distance.COSINE,
# #     ),
# # )

# client.recreate_collection(
#     collection_name="parties_manifesto",
#     vectors_config=VectorParams(size=embedding_dim, distance=Distance.COSINE)
# )

# points = [
#     PointStruct(
#         id=i,
#         vector=embeddings[i],
#         payload={"text": text_chunks_list[i]}
#     )
#     for i in range(len(embeddings))
# ]



# client.upsert(
#     collection_name="parties_manifesto",
#     points=points
# )

# print("✅ Embeddings stored successfully!")


# # client.upsert()


# # QDRANT_URL="http://localhost:6333" \
# # COLLECTION_NAME="parties_manifesto" \
# # EMBEDDING_MODEL="BAAI/bge-small-en-v1.5" \
# # uvx mcp-server-qdrant









# import os
# import yaml
# from pyprojroot import here
# from langchain_chroma import Chroma
# from langchain_community.document_loaders import PyPDFLoader
# from langchain_openai import OpenAIEmbeddings
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from dotenv import load_dotenv
#
#
# class PrepareVectorDB:
#     """
#     A class to prepare and manage a Vector Database (VectorDB) using documents from a specified directory.
#     The class performs the following tasks:
#     - Loads and splits documents (PDFs).
#     - Splits the text into chunks based on the specified chunk size and overlap.
#     - Embeds the document chunks using a specified embedding model.
#     - Stores the embedded vectors in a persistent VectorDB directory.
#
#     Attributes:
#         doc_dir (str): Path to the directory containing documents (PDFs) to be processed.
#         chunk_size (int): The maximum size of each chunk (in characters) into which the document text will be split.
#         chunk_overlap (int): The number of overlapping characters between consecutive chunks.
#         embedding_model (str): The name of the embedding model to be used for generating vector representations of text.
#         vectordb_dir (str): Directory where the resulting vector database will be stored.
#         collection_name (str): The name of the collection to be used within the vector database.
#
#     Methods:
#         path_maker(file_name: str, doc_dir: str) -> str:
#             Creates a full file path by joining the given directory and file name.
#
#         run() -> None:
#             Executes the process of reading documents, splitting text, embedding them into vectors, and
#             saving the resulting vector database. If the vector database directory already exists, it skips
#             the creation process.
#     """
#
#     def __init__(self,
#                  doc_dir: str,
#                  chunk_size: int,
#                  chunk_overlap: int,
#                  embedding_model: str,
#                  vectordb_dir: str,
#                  collection_name: str
#                  ) -> None:
#
#         self.doc_dir = doc_dir
#         self.chunk_size = chunk_size
#         self.chunk_overlap = chunk_overlap
#         self.embedding_model = embedding_model
#         self.vectordb_dir = vectordb_dir
#         self.collection_name = collection_name
#
#     def path_maker(self, file_name: str, doc_dir):
#         """
#         Creates a full file path by joining the provided directory and file name.
#
#         Args:
#             file_name (str): Name of the file.
#             doc_dir (str): Path of the directory.
#
#         Returns:
#             str: Full path of the file.
#         """
#         return os.path.join(here(doc_dir), file_name)
#
#     def run(self):
#         """
#         Executes the main logic to create and store document embeddings in a VectorDB.
#
#         If the vector database directory doesn't exist:
#         - It loads PDF documents from the `doc_dir`, splits them into chunks,
#         - Embeds the document chunks using the specified embedding model,
#         - Stores the embeddings in a persistent VectorDB directory.
#
#         If the directory already exists, it skips the embedding creation process.
#
#         Prints the creation status and the number of vectors in the vector database.
#
#         Returns:
#             None
#         """
#         if not os.path.exists(here(self.vectordb_dir)):
#             # If it doesn't exist, create the directory and create the embeddings
#             os.makedirs(here(self.vectordb_dir))
#             print(f"Directory '{self.vectordb_dir}' was created.")
#
#             file_list = os.listdir(here(self.doc_dir))
#             docs = [PyPDFLoader(self.path_maker(
#                 fn, self.doc_dir)).load_and_split() for fn in file_list]
#             docs_list = [item for sublist in docs for item in sublist]
#
#             text_splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
#                 chunk_size=self.chunk_size, chunk_overlap=self.chunk_overlap
#             )
#             doc_splits = text_splitter.split_documents(docs_list)
#             # Add to vectorDB
#             vectordb = Chroma.from_documents(
#                 documents=doc_splits,
#                 collection_name=self.collection_name,
#                 embedding=OpenAIEmbeddings(model=self.embedding_model),
#                 persist_directory=str(here(self.vectordb_dir))
#             )
#             print("VectorDB is created and saved.")
#             print("Number of vectors in vectordb:",
#                   vectordb._collection.count(), "\n\n")
#         else:
#             print(f"Directory '{self.vectordb_dir}' already exists.")
#
#
# if __name__ == "__main__":
#     load_dotenv()
#     os.environ['OPENAI_API_KEY'] = os.getenv("OPEN_AI_API_KEY")
#
#     with open(here("configs/tools_config.yml")) as cfg:
#         app_config = yaml.load(cfg, Loader=yaml.FullLoader)
#
#     # Uncomment the following configs to run for swiss airline policy document
#     # chunk_size = app_config["manifesto_rag"]["chunk_size"]
#     # chunk_overlap = app_config["manifesto_rag"]["chunk_overlap"]
#     # embedding_model = app_config["manifesto_rag"]["embedding_model"]
#     # vectordb_dir = app_config["manifesto_rag"]["vectordb"]
#     # collection_name = app_config["manifesto_rag"]["collection_name"]
#     # # doc_dir = app_config["manifesto_rag"]["unstructured_docs"]
#
#     # prepare_db_instance = PrepareVectorDB(
#     #     doc_dir=doc_dir,
#     #     chunk_size=chunk_size,
#     #     chunk_overlap=chunk_overlap,
#     #     embedding_model=embedding_model,
#     #     vectordb_dir=vectordb_dir,
#     #     collection_name=collection_name)
#
#     # prepare_db_instance.run()
#
#     # Uncomment the following configs to run for stories document
#     chunk_size = app_config["social_medial_insights_rag"]["chunk_size"]
#     chunk_overlap = app_config["social_medial_insights_rag"]["chunk_overlap"]
#     embedding_model = app_config["social_medial_insights_rag"]["embedding_model"]
#     vectordb_dir = app_config["social_medial_insights_rag"]["vectordb"]
#     collection_name = app_config["social_medial_insights_rag"]["collection_name"]
#     doc_dir = app_config["social_medial_insights_rag"]["unstructured_docs"]
#
#     prepare_db_instance = PrepareVectorDB(
#         doc_dir=doc_dir,
#         chunk_size=chunk_size,
#         chunk_overlap=chunk_overlap,
#         embedding_model=embedding_model,
#         vectordb_dir=vectordb_dir,
#         collection_name=collection_name)
#
#     prepare_db_instance.run()


import os
import yaml
from pyprojroot import here
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
# from langchain_openai import OpenAIEmbeddings
# from langchain_community.embeddings import OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv

from constants import *
from langchain.embeddings import HuggingFaceEmbeddings


class PrepareVectorDB:
    """
    A class to prepare and manage a Vector Database (VectorDB) using documents from a specified directory.
    The class performs the following tasks:
    - Loads and splits documents (PDFs).
    - Splits the text into chunks based on the specified chunk size and overlap.
    - Embeds the document chunks using a specified embedding model.
    - Stores the embedded vectors in a persistent VectorDB directory.

    Attributes:
        doc_dir (str): Path to the directory containing documents (PDFs) to be processed.
        chunk_size (int): The maximum size of each chunk (in characters) into which the document text will be split.
        chunk_overlap (int): The number of overlapping characters between consecutive chunks.
        embedding_model (str): The name of the embedding model to be used for generating vector representations of text.
        vectordb_dir (str): Directory where the resulting vector database will be stored.
        collection_name (str): The name of the collection to be used within the vector database.

    Methods:
        path_maker(file_name: str, doc_dir: str) -> str:
            Creates a full file path by joining the given directory and file name.

        run() -> None:
            Executes the process of reading documents, splitting text, embedding them into vectors, and
            saving the resulting vector database. If the vector database directory already exists, it skips
            the creation process.
    """

    def __init__(self,
                 doc_dir: str,
                 chunk_size: int,
                 chunk_overlap: int,
                 embedding_model: str,
                 vectordb_dir: str,
                 collection_name: str
                 ) -> None:

        self.doc_dir = doc_dir
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.embedding_model = embedding_model
        self.vectordb_dir = vectordb_dir
        self.collection_name = collection_name

    def path_maker(self, file_name: str, doc_dir):
        """
        Creates a full file path by joining the provided directory and file name.

        Args:
            file_name (str): Name of the file.
            doc_dir (str): Path of the directory.

        Returns:
            str: Full path of the file.
        """
        return os.path.join(doc_dir, file_name)

    def run(self):
        """
        Executes the main logic to create and store document embeddings in a VectorDB.

        If the vector database directory doesn't exist:
        - It loads PDF documents from the `doc_dir`, splits them into chunks,
        - Embeds the document chunks using the specified embedding model,
        - Stores the embeddings in a persistent VectorDB directory.

        If the directory already exists, it skips the embedding creation process.

        Prints the creation status and the number of vectors in the vector database.

        Returns:
            None
        """
        if not os.path.exists(self.vectordb_dir):
            # If it doesn't exist, create the directory and create the embeddings
            os.makedirs(self.vectordb_dir)
            print(f"Directory '{self.vectordb_dir}' was created.")

            file_list = os.listdir(self.doc_dir)
            docs = [PyPDFLoader(self.path_maker(
                fn, self.doc_dir)).load_and_split() for fn in file_list]
            docs_list = [item for sublist in docs for item in sublist]

            text_splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
                chunk_size=self.chunk_size, chunk_overlap=self.chunk_overlap
            )
            doc_splits = text_splitter.split_documents(docs_list)
            # Add to vectorDB
            vectordb = Chroma.from_documents(
                documents=doc_splits,
                collection_name=self.collection_name,
                # embedding_function = OllamaEmbeddings(),
                embedding=HuggingFaceEmbeddings(model_name=self.embedding_model),
                persist_directory=str(self.vectordb_dir)
            )
            print("VectorDB is created and saved.")
            print("Number of vectors in vectordb:",
                  vectordb._collection.count(), "\n\n")
        else:
            print(f"Directory '{self.vectordb_dir}' already exists.")


if __name__ == "__main__":
    # load_dotenv()
    # os.environ['OPENAI_API_KEY'] = os.getenv("OPEN_AI_API_KEY")

    # with open(here("configs/tools_config.yml")) as cfg:
    #     app_config = yaml.load(cfg, Loader=yaml.FullLoader)

    doc_dir = DOCUMENT_PATH

    # Uncomment the following configs to run for swiss airline policy document
    chunk_size = 500
    chunk_overlap = 100
    embedding_model = "all-MiniLM-L6-v2"
    vectordb_dir = "manifesto_vectordb"
    collection_name = "manifesto-rag-chroma"
    # doc_dir = app_config["manifesto_rag"]["unstructured_docs"]

    print(f"Using {embedding_model} model to create embeddings and store in vectorDB")

    prepare_db_instance = PrepareVectorDB(
        doc_dir=doc_dir,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        embedding_model=embedding_model,
        vectordb_dir=vectordb_dir,
        collection_name=collection_name)

    prepare_db_instance.run()