from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Mapping as _Mapping, Optional as _Optional

DESCRIPTOR: _descriptor.FileDescriptor

class MsgRequest(_message.Message):
    __slots__ = ["id", "interface", "amount", "writeset"]
    class WritesetEntry(_message.Message):
        __slots__ = ["key", "value"]
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    ID_FIELD_NUMBER: _ClassVar[int]
    INTERFACE_FIELD_NUMBER: _ClassVar[int]
    AMOUNT_FIELD_NUMBER: _ClassVar[int]
    WRITESET_FIELD_NUMBER: _ClassVar[int]
    id: int
    interface: str
    amount: int
    writeset: _containers.ScalarMap[str, int]
    def __init__(self, id: _Optional[int] = ..., interface: _Optional[str] = ..., amount: _Optional[int] = ..., writeset: _Optional[_Mapping[str, int]] = ...) -> None: ...

class MsgResponse(_message.Message):
    __slots__ = ["id", "result", "balance", "writeset"]
    class WritesetEntry(_message.Message):
        __slots__ = ["key", "value"]
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    ID_FIELD_NUMBER: _ClassVar[int]
    RESULT_FIELD_NUMBER: _ClassVar[int]
    BALANCE_FIELD_NUMBER: _ClassVar[int]
    WRITESET_FIELD_NUMBER: _ClassVar[int]
    id: int
    result: str
    balance: int
    writeset: _containers.ScalarMap[str, int]
    def __init__(self, id: _Optional[int] = ..., result: _Optional[str] = ..., balance: _Optional[int] = ..., writeset: _Optional[_Mapping[str, int]] = ...) -> None: ...
