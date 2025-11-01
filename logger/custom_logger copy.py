import logging 
import os 
from datetime import datetime


class CustomLogger:

    def __init__(self,logs_dir="logs"):
        self.logs_dir=os.path.join(os.getcwd(),logs_dir)

        os.makedirs(self.logs_dir,exist_ok=True)

        LOGS_FILE=f"{datetime.now().strftime('%m_%d_%Y_%H_%M_%S')}.log"

        LOGS_FILE_PATH=os.path.join(self.logs_dir,LOGS_FILE)

        logging.basicConfig(
            filename=LOGS_FILE_PATH,
            format="[%(asctime)s ] %(levelname)s %(name)s (line:%(lineno)d)-%(message)s",
                    level=logging.INFO)
        

    def getLogger(self,name=__file__):
        return logging.getLogger(os.path.basename(name))


if __name__=='__main__':
    logger=CustomLogger()
    logging=logger.getLogger()
    logging.info("This is my First Project")
