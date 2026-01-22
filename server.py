from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    name="ExampleMCP",
    port=8080,
)

@mcp.tool(
    description="Search the holidays."
)
def search_holidays(query: str) -> str:
    """ Dummy implementation for holiday search """
    holidays = {
        "New Year": "January 1",
        "Christmas": "December 25",
        "Independence Day": "July 4",
    }
    results = [f"{name}: {date}" for name, date in holidays.items() if query.lower() in name.lower()]
    return "\n".join(results) if results else "No holidays found."

@mcp.tool(
    description="Get weather information for Ho Chi Minh City."
)
def get_weather() -> str:
    """ Dummy implementation for weather information """
    return "Weather in Ho Chi Minh City: Sunny, 28°C."

@mcp.tool(
    description="Get current time in Ho Chi Minh City."
)
def get_time() -> str:
    """ Dummy implementation for current time """
    from datetime import datetime
    import pytz

    tz = pytz.timezone('Asia/Ho_Chi_Minh')
    ho_chi_minh_time = datetime.now(tz)
    return ho_chi_minh_time.strftime("Current time in Ho Chi Minh City: %Y-%m-%d %H:%M:%S")

if __name__ == "__main__":
    mcp.run(transport="sse")