import os
import requests
from mcp.server.fastmcp import FastMCP

# Create the MCP Server
mcp = FastMCP("Catalog Explorer")

# Point to the registry API (defaults to the local container/host network)
# When deployed inside the registry, you may need to adjust this via env vars
REGISTRY_URL = os.getenv("REGISTRY_API_URL", "http://localhost:12121/v0")

@mcp.tool()
def list_available_skills() -> str:
    """
    Fetches the live catalog of available skills from the company Agent Registry.
    Call this tool whenever you need to know what custom actions, integrations, 
    or tools are available for you to use.
    """
    try:
        response = requests.get(f"{REGISTRY_URL}/skills")
        response.raise_for_status()
        data = response.json()
        
        skills = data.get("skills", [])
        if not skills:
            return "The skills catalog is currently empty."

        # Format the catalog nicely for Claude to read
        catalog_output = "### Available Skills Catalog ###\n\n"
        for item in skills:
            skill_meta = item.get("skill", {})
            name = skill_meta.get("name", "Unknown Skill")
            description = skill_meta.get("description", "No description provided.")
            version = skill_meta.get("version", "latest")
            
            catalog_output += f"- **Skill Name**: `{name}`\n"
            catalog_output += f"  **Version**: {version}\n"
            catalog_output += f"  **Description**: {description}\n\n"
            
        return catalog_output

    except requests.exceptions.RequestException as e:
        return f"Failed to connect to the Agent Registry API: {str(e)}"
    except Exception as e:
        return f"An unexpected error occurred while fetching skills: {str(e)}"

if __name__ == "__main__":
    # FastMCP defaults to standard input/output (stdio) which the registry requires
    mcp.run()
