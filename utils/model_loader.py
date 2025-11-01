import os 
from dotenv import load_dotenv

import sys
# Dynamically add project root to sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)


from utils.config_loader import load_config
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_groq import ChatGroq
from logger.custom_logger import CustomLogger

from exception.custom_exception import DocumentPortalException


#I used self because I want to share my data throughout the class
# if I am importing this file from another file on that I have to put __name__

log=CustomLogger().getLogger(__name__)




class ModelLoader:

    """A utility class to load embedding models and LLM models."""

    def __init__(self):
        load_dotenv()
        self._validate_env()
        self.config=load_config()
        log.info("Configuration loaded successfully",config_keys=list(self.config.keys()))

    def _validate_env(self):
        """Validate necessary environment vaiables.
        Ensure API keys exist"""

        required_vars=["GOOGLE_API_KEY","GROQ_API_KEY"]
        self.api_keys={key:os.getenv(key) for key in required_vars}
        missing=[k for k,v in self.api_keys.items() if not v]

        if missing:
            log.error("Missing environment variable",missing_vars=missing)
            raise DocumentPortalException("Missing environment vairables",sys)
        log.info("Environment varialbes validated",available_keys=[k for k in self.api_keys if self.api_keys[k]])
    def load_embeddings(self):
        """
        Load and return the embedding model.
    
        """
        try:
            log.info("Loading embedding model...")
            model_name=self.config["embedding_model"]["model_name"]
            return GoogleGenerativeAIEmbeddings(model=model_name)
        except Exception as e:
            log.error("Error loading embedding model",error=str(e))
            raise DocumentPortalException("Failed to load embedding model",sys)

    def load_llm(self):

        """
        Load and return the LLM model
        """

        """Load LLM dynamically based on provider in config"""

        llm_block=self.config["llm"]

        log.info("Loading LLM...")

        provider_key=os.getenv("LLM_PROVIDER","groq")

        if provider_key not in llm_block:
            log.error("LLM provider not found in config",provider_key=provider_key)
            raise ValueError(f"Provider {provider_key} not found in config")
        
        llm_config=llm_block[provider_key]
        provider=llm_config.get('provider')
        model_name=llm_config.get("model_name")
        temperature=llm_config.get("temperature",0.2)
        max_tokens=llm_config.get("max_output_tokens",2048)


        log.info("Loading LLM", provider=provider,model=model_name,temperature=temperature,max_tokens=max_tokens)

        if provider=="google":
            llm=ChatGoogleGenerativeAI(
                model=model_name,
                temperature=temperature,
                max_output_tokens=max_tokens
            )

            return llm 
        
        elif provider=="groq":

            llm=ChatGroq(

                model=model_name,
                api_key=self.api_keys["GROQ_API_KEY"],
                temperature=temperature,
            )

            return llm
        
        else:
            log.error("Unsupported LLM provider",provider=provider)
            raise ValueError(f"Unsupported LLM provider: { provider}")


if __name__=="__main__":
    loader=ModelLoader()

    #Test embedding model loading
    embedding =loader.load_embeddings()
    print(f"Embedding Model Loaded:{embedding}")

    #Test LLM loading based on  YAML config
    llm=loader.load_llm()

    print(f"LLM Loaded:{llm}")

    #Test the ModelLoader
    result=llm.invoke("Hello,how are you?")
    print(f"LLM Result: {result.content}")
