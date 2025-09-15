from datetime import datetime
import json
from pathlib import Path
from typing import Any, Dict, Literal, cast
from zoneinfo import ZoneInfo

from pydantic import BaseModel


class Message(BaseModel):
    value: Dict[str, Any]

    @property
    def message_type(self) -> Literal["assistant", "summary", "system", "user"]:
        return self.value["type"]

    def _timestamp(self) -> datetime:
        return datetime.fromisoformat(self.value["timestamp"]).astimezone(
            ZoneInfo("Asia/Tokyo")
        )

    def _uuid(self) -> str:
        return self.value["uuid"]


class SummaryMessage(Message):
    @property
    def summary(self) -> str:
        return self.value["summary"]


class SystemMessage(Message):
    @property
    def content(self) -> str:
        return self.value["content"]

    @property
    def timestamp(self) -> datetime:
        return self._timestamp()

    @property
    def uuid(self) -> str:
        return self._uuid()


class ToolResult(BaseModel):
    tool_use_id: str
    content: str | list


class UserMessage(Message):
    @property
    def timestamp(self) -> datetime:
        return self._timestamp()

    @property
    def uuid(self) -> str:
        return self._uuid()

    @property
    def content(self) -> str:
        content = self.value["message"]["content"]
        if isinstance(content, str):
            return content
        content = cast(list[Dict[str, Any]], content)
        if len(content) > 1:
            ...  # TODO 警告
        content = content[0]
        if content["type"] != "text":
            ...  # TODO 警告
        return content["text"]

    @property
    def is_tool_result(self) -> bool:
        return "toolUseResult" in self.value

    @property
    def tool_result(self) -> ToolResult:
        v = self.value["message"]["content"][0]
        tool_use_id = v["tool_use_id"]
        content = v["content"]
        return ToolResult(tool_use_id=tool_use_id, content=content)


class AssistantContent(BaseModel):
    value: Dict[str, Any]

    @property
    def content_type(self) -> Literal["text", "thinking", "tool_use"]:
        return self.value["type"]

    @property
    def text(self) -> str:
        return self.value["text"]

    @property
    def thinking(self) -> str:
        return self.value["thinking"]

    @property
    def tool_use_id(self) -> str:
        return self.value["id"]

    @property
    def name(self) -> str:
        return self.value["name"]

    @property
    def input(self) -> Dict[str, Any]:
        return self.value["input"]


class AssistantMessage(Message):
    @property
    def timestamp(self) -> datetime:
        return self._timestamp()

    @property
    def uuid(self) -> str:
        return self._uuid()

    @property
    def contents(self) -> list[AssistantContent]:
        cs: list[AssistantContent] = []
        for content in cast(list[Dict[str, Any]], self.value["message"]["content"]):
            c = AssistantContent(value=content)
            cs.append(c)
        return cs


class MessageManager(BaseModel):
    messages: list[Message]
    tool_results: Dict[str, ToolResult]

    def find_tool_result(self, tool_use_id: str) -> ToolResult | None:
        return self.tool_results.get(tool_use_id)

    def count(self) -> int:
        return len(self.messages) + len(self.tool_results)

    @staticmethod
    def load_messages(session_file: Path) -> "MessageManager":
        messages: list[Message] = []
        tool_results: Dict[str, ToolResult] = {}
        with session_file.open(mode="r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                value = cast(Dict[str, Any], json.loads(line))

                message_type = value["type"]
                match message_type:
                    case "assistant":
                        message = AssistantMessage(value=value)
                        messages.append(message)
                    case "summary":
                        message = SummaryMessage(value=value)
                        messages.append(message)
                    case "system":
                        message = SystemMessage(value=value)
                        messages.append(message)
                    case "user":
                        message = UserMessage(value=value)
                        if message.is_tool_result:
                            tool_result = message.tool_result
                            tool_results[tool_result.tool_use_id] = tool_result
                        else:
                            messages.append(message)

        return MessageManager(messages=messages, tool_results=tool_results)
