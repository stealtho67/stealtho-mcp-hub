import subprocess
from typing import List, Optional


def _run_docker_command(args: List[str]) -> Optional[str]:
    try:
        result = subprocess.run(
            ["docker"] + args,
            capture_output=True, text=True, timeout=30,
        )
        if result.returncode == 0:
            return result.stdout
        return None
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return None


def get_docker_status() -> dict:
    containers_output = _run_docker_command(
        ["ps", "-a", "--format", "{{.ID}}|{{.Image}}|{{.Names}}|{{.Status}}|{{.Ports}}"]
    )
    images_output = _run_docker_command(
        ["images", "--format", "{{.Repository}}|{{.Tag}}|{{.ID}}|{{.Size}}"]
    )

    if containers_output is None:
        return {"status": "unavailable", "containers": [], "images": [], "error": "Docker not available"}

    containers = []
    for line in containers_output.strip().split("\n"):
        if not line.strip():
            continue
        parts = line.split("|", 4)
        if len(parts) >= 4:
            containers.append({
                "id": parts[0],
                "image": parts[1],
                "name": parts[2],
                "status": parts[3],
                "ports": parts[4] if len(parts) > 4 else "",
            })

    images = []
    if images_output:
        for line in images_output.strip().split("\n"):
            if not line.strip():
                continue
            parts = line.split("|", 3)
            if len(parts) >= 3:
                images.append({
                    "repository": parts[0],
                    "tag": parts[1],
                    "id": parts[2],
                    "size": parts[3] if len(parts) > 3 else "",
                })

    running = sum(1 for c in containers if "Up" in c["status"] or "running" in c["status"].lower())

    return {
        "status": "available",
        "containers": containers,
        "images": images,
        "stats": {
            "total_containers": len(containers),
            "running": running,
            "stopped": len(containers) - running,
            "total_images": len(images),
        },
    }
