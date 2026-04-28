"""WeChat menu schemas."""

from pydantic import BaseModel, Field


class MenuButton(BaseModel):
    """Menu button definition."""

    type: str = Field(..., description="Button type: view, click, miniprogram, etc.")
    name: str = Field(..., max_length=16, description="Button name (max 16 chars)")
    url: str | None = Field(None, description="URL for view type buttons")
    key: str | None = Field(None, description="Key for click type buttons")
    sub_button: list["MenuButton"] | None = Field(None, description="Sub-buttons for parent menu")


class MenuStructure(BaseModel):
    """WeChat custom menu structure."""

    button: list[MenuButton] = Field(..., max_length=3, description="Top-level buttons (max 3)")


class MenuResponse(BaseModel):
    """Response from menu operations."""

    errcode: int = Field(..., description="Error code (0 = success)")
    errmsg: str = Field(..., description="Error message")
