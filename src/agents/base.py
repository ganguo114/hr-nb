from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from loguru import logger


class BaseAgent(ABC):
    def __init__(self, llm_client: Any):
        self.llm = llm_client
        self.name = self.__class__.__name__

    @abstractmethod
    def run(self, **kwargs) -> Any:
        raise NotImplementedError

    def _log_start(self) -> None:
        logger.info(f"[{self.name}] 开始执行")

    def _log_done(self) -> None:
        logger.info(f"[{self.name}] 执行完成")


class VisionBaseAgent(ABC):
    def __init__(self, vision_client: Any):
        self.vision = vision_client
        self.name = self.__class__.__name__

    @abstractmethod
    def run(self, **kwargs) -> Any:
        raise NotImplementedError

    def _log_start(self) -> None:
        logger.info(f"[{self.name}] 开始执行")

    def _log_done(self) -> None:
        logger.info(f"[{self.name}] 执行完成")
