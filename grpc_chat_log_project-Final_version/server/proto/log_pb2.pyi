from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class LogEntry(_message.Message):
    __slots__ = ("id_utilisateur", "niveau_gravite", "message", "composant", "horodatage_unix")
    ID_UTILISATEUR_FIELD_NUMBER: _ClassVar[int]
    NIVEAU_GRAVITE_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    COMPOSANT_FIELD_NUMBER: _ClassVar[int]
    HORODATAGE_UNIX_FIELD_NUMBER: _ClassVar[int]
    id_utilisateur: str
    niveau_gravite: str
    message: str
    composant: str
    horodatage_unix: int
    def __init__(self, id_utilisateur: _Optional[str] = ..., niveau_gravite: _Optional[str] = ..., message: _Optional[str] = ..., composant: _Optional[str] = ..., horodatage_unix: _Optional[int] = ...) -> None: ...

class LogResponse(_message.Message):
    __slots__ = ("succes", "message_retour")
    SUCCES_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_RETOUR_FIELD_NUMBER: _ClassVar[int]
    succes: bool
    message_retour: str
    def __init__(self, succes: bool = ..., message_retour: _Optional[str] = ...) -> None: ...

class LogAnalysisRequest(_message.Message):
    __slots__ = ("id_utilisateur", "niveau_gravite_min", "limite_resultats")
    ID_UTILISATEUR_FIELD_NUMBER: _ClassVar[int]
    NIVEAU_GRAVITE_MIN_FIELD_NUMBER: _ClassVar[int]
    LIMITE_RESULTATS_FIELD_NUMBER: _ClassVar[int]
    id_utilisateur: str
    niveau_gravite_min: str
    limite_resultats: int
    def __init__(self, id_utilisateur: _Optional[str] = ..., niveau_gravite_min: _Optional[str] = ..., limite_resultats: _Optional[int] = ...) -> None: ...

class LogAnalysisResponse(_message.Message):
    __slots__ = ("logs", "nombre_total")
    LOGS_FIELD_NUMBER: _ClassVar[int]
    NOMBRE_TOTAL_FIELD_NUMBER: _ClassVar[int]
    logs: _containers.RepeatedCompositeFieldContainer[LogEntry]
    nombre_total: int
    def __init__(self, logs: _Optional[_Iterable[_Union[LogEntry, _Mapping]]] = ..., nombre_total: _Optional[int] = ...) -> None: ...
