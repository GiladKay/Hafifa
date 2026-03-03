# Configure logging to a file
import logging


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        # logging.FileHandler("app_log.log"), # Saves to this file
        logging.StreamHandler()             # Still prints to terminal
    ]
)

logger = logging.getLogger(__name__)