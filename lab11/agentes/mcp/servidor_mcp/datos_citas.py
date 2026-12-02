"""Datos FICTICIOS de la agenda del día de CitaSalud Arequipa (para la herramienta citas_del_dia).

Los pacientes se identifican con un alias (P-001...), nunca con DNI ni nombre: el servidor MCP
no necesita datos personales para responder consultas de agenda.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class CitaAgenda:
    id: int
    fecha: str          # AAAA-MM-DD
    hora: str           # HH:MM
    paciente: str       # alias anonimizado
    especialidad: str
    medico: str
    sede: str
    estado: str         # nombre de un estado del dominio (despues.estados)


CITAS = [
    CitaAgenda(101, "2026-10-27", "08:00", "P-001", "MEDICINA_GENERAL", "Dr. Ccama",    "HOSPITAL", "ATENDIDA"),
    CitaAgenda(102, "2026-10-27", "09:00", "P-002", "MEDICINA_GENERAL", "Dr. Mamani",   "CLINICA",  "CONFIRMADA"),
    CitaAgenda(103, "2026-10-27", "09:30", "P-003", "PEDIATRIA",        "Dr. Chambi",   "HOSPITAL", "NO_ASISTIO"),
    CitaAgenda(104, "2026-10-27", "10:00", "P-004", "MEDICINA_GENERAL", "Dra. Quispe",  "CLINICA",  "CONFIRMADA"),
    CitaAgenda(105, "2026-10-27", "11:00", "P-005", "PEDIATRIA",        "Dr. Condori",  "CLINICA",  "CANCELADA"),
    CitaAgenda(106, "2026-10-27", "15:00", "P-006", "CARDIOLOGIA",      "Dra. Valdez",  "HOSPITAL", "SOLICITADA"),
    CitaAgenda(107, "2026-10-28", "08:00", "P-007", "MEDICINA_GENERAL", "Dra. Flores",  "CLINICA",  "CONFIRMADA"),
    CitaAgenda(108, "2026-10-28", "14:00", "P-008", "MEDICINA_GENERAL", "Dra. Apaza",   "HOSPITAL", "CONFIRMADA"),
    CitaAgenda(109, "2026-10-29", "15:30", "P-009", "CARDIOLOGIA",      "Dra. Huamani", "CLINICA",  "SOLICITADA"),
]
