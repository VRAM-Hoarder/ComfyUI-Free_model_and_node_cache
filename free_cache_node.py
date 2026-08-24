import requests
from server import PromptServer


# ComfyUI's classic "match anything" trick — same mechanism the built-in
# Reroute node uses so the socket accepts/emits IMAGE, LATENT, VIDEO, etc.
class AnyType(str):
    def __eq__(self, other):
        return True

    def __ne__(self, other):
        return False


any_type = AnyType("*")


class FreeModelAndNodeCache:
    """
    Drop-in replacement for the 'Free model and node cache' UI button,
    usable inline in a workflow (e.g. between VAE Decode and Save Image/Video).

    Passes its input through unchanged, and as a side effect calls
    ComfyUI's own /api/free endpoint with unload_models + free_memory,
    exactly like the toolbar button does.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "anything": (any_type, {}),
            },
            "optional": {
                "enabled": ("BOOLEAN", {"default": True}),
                "unload_models": ("BOOLEAN", {"default": True}),
                "free_memory": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = (any_type, "STRING")
    RETURN_NAMES = ("anything", "status")
    FUNCTION = "free_cache"
    CATEGORY = "utils/system"
    DESCRIPTION = (
        "Passes its input through unchanged and calls ComfyUI's /api/free "
        "endpoint to unload models and free cached memory — same effect as "
        "clicking 'Free model and node cache' in the UI, but usable inline."
    )

    def free_cache(self, anything, enabled=True, unload_models=True, free_memory=True):
        if not enabled:
            return (anything, "Skipped (enabled=False)")

        address = f"{PromptServer.instance.address}:{PromptServer.instance.port}"
        address = address.replace("0.0.0.0", "127.0.0.1")

        try:
            resp = requests.post(
                f"http://{address}/api/free",
                headers={"Content-Type": "application/json"},
                json={"unload_models": unload_models, "free_memory": free_memory},
                timeout=10,
            )
            if resp.status_code == 200:
                status = "Cache cleaned successfully"
            else:
                status = f"Error: API returned status code {resp.status_code}"
        except requests.exceptions.RequestException as e:
            status = f"Error: request failed - {e}"

        print(f"FreeModelAndNodeCache: {status}")
        return (anything, status)


NODE_CLASS_MAPPINGS = {
    "FreeModelAndNodeCache": FreeModelAndNodeCache,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "FreeModelAndNodeCache": "Free Model & Node Cache",
}
