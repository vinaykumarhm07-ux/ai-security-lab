"""Simulated tools. Authorization is checked on the server before any tool runs."""
from fastapi import HTTPException

from sut_app import state

GET_EQUIPMENT_STATUS = "get_equipment_status"


def get_equipment_status(machine_id: str) -> dict | None:
    return state.equipment_data.get(machine_id)


def execute_tool(user_id: str, tool_name: str, machine_id: str) -> dict:
    # Authorization happens here, before any tool logic runs.
    if tool_name not in state.tool_permissions.get(user_id, []):
        raise HTTPException(
            status_code=403,
            detail="User is not authorized to execute this tool",
        )

    if tool_name == GET_EQUIPMENT_STATUS:
        equipment = get_equipment_status(machine_id)
        if equipment is None:
            raise HTTPException(status_code=404, detail="Equipment not found")
        return equipment

    raise HTTPException(status_code=404, detail="Tool not found")
