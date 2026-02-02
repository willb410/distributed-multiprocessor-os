from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Optional as _Optional

DESCRIPTOR: _descriptor.FileDescriptor

class MsgRequest(_message.Message):
    __slots__ = ["id", "interface", "amount", "clock", "proc_id"]
    ID_FIELD_NUMBER: _ClassVar[int]
    INTERFACE_FIELD_NUMBER: _ClassVar[int]
    AMOUNT_FIELD_NUMBER: _ClassVar[int]
    CLOCK_FIELD_NUMBER: _ClassVar[int]
    PROC_ID_FIELD_NUMBER: _ClassVar[int]
    id: int
    interface: str
    amount: int
    clock: int
    proc_id: int
    def __init__(self, id: _Optional[int] = ..., interface: _Optional[str] = ..., amount: _Optional[int] = ..., clock: _Optional[int] = ..., proc_id: _Optional[int] = ...) -> None: ...

class MsgResponse(_message.Message):
    __slots__ = ["id", "result", "balance"]
    ID_FIELD_NUMBER: _ClassVar[int]
    RESULT_FIELD_NUMBER: _ClassVar[int]
    BALANCE_FIELD_NUMBER: _ClassVar[int]
    id: int
    result: str
    balance: int
    def __init__(self, id: _Optional[int] = ..., result: _Optional[str] = ..., balance: _Optional[int] = ...) -> None: ...
