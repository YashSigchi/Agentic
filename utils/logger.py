import logging
from utils.config import Config
from rich.logging import RichHandler
Config.LOGS_DIR.mkdir(parents=True, exist_ok=True)
_LOG_FILE = Config.LOGS_DIR / "app.log"
_logger = logging.getLogger("CustomerSupportAI")
_logger.setLevel(getattr(logging, Config.LOG_LEVEL, logging.INFO))
_file_fmt = logging.Formatter(
    "%(asctime)s | %(name)-30s | %(levelname)-8s | %(message)s"
)
_file_handler = logging.FileHandler(_LOG_FILE)
_file_handler.setFormatter(_file_fmt)
_file_handler.setLevel(logging.DEBUG)
_console_handler = RichHandler(
    rich_tracebacks=True,
    markup=True,
    show_path=False,
)
_console_handler.setLevel(getattr(logging, Config.LOG_LEVEL, logging.INFO))
if not _logger.handlers:
    _logger.addHandler(_file_handler)
    _logger.addHandler(_console_handler)
def get_logger(name: str = "CustomerSupportAI") -> logging.Logger:
    return logging.getLogger(name)