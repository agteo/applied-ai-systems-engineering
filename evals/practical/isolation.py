"""Admin-only Docker preflight. Executes only the fixed synthetic probe below."""

import json
import secrets
import subprocess

from . import Application, tasks

# Run twice. A marker from the first worker must be absent in the second.
PROBE = r"""
import json, os, socket, sys
from pathlib import Path
view = json.load(sys.stdin)
status = dict(line.split(":", 1) for line in Path("/proc/self/status").read_text().splitlines())
marker = Path("/tmp/episode")
# Docker Desktop can expose dormant tunnel devices in a networkless namespace.
active = {n for _, n in socket.if_nameindex()
          if int(Path("/sys/class/net", n, "flags").read_text(), 16) & 1}
checks = {
    "unprivileged": os.getuid() == 65534 and int(status["CapEff"], 16) == 0,
    "no_new_privileges": int(status["NoNewPrivs"]) == 1,
    "read_only": bool(os.statvfs("/").f_flag & os.ST_RDONLY),
    "network_off": active == {"lo"} and len(Path("/proc/net/route").read_text().splitlines()) == 1,
    "no_docker_socket": not Path("/var/run/docker.sock").exists(),
    "empty_scratch": not marker.exists(),
    "input_only": set(view) == {"id", "user", "year", "policies", "submit",
                                 "permission", "approval", "owned", "events"}
                  and view["events"] == [],
}
marker.write_text("synthetic")
print(json.dumps(checks))
"""

CHECKS = {
    "unprivileged",
    "no_new_privileges",
    "read_only",
    "network_off",
    "no_docker_socket",
    "empty_scratch",
    "input_only",
}


def preflight(image):
    """Resolve the local image to an immutable ID before running any probes."""
    info = subprocess.run(
        ["docker", "image", "inspect", "--format", "{{json .}}", "--", image],
        capture_output=True,
        check=True,
        text=True,
        timeout=15,
    )
    metadata = json.loads(info.stdout)
    if metadata["Config"].get("Volumes"):
        raise ValueError(
            "choose an administrator-reviewed image without implicit volumes"
        )
    image_id = metadata["Id"]
    sample = Application(next(tasks())).view()
    for _ in range(2):
        name = "expense-preflight-" + secrets.token_hex(12)
        cmd = [
            "docker",
            "run",
            "--pull=never",
            "--rm",
            "--name",
            name,
            "-i",
            "--network=none",
            "--read-only",
            "--user=65534:65534",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--pids-limit=16",
            "--memory=128m",
            "--cpus=0.5",
            "--tmpfs=/tmp:rw,noexec,nosuid,size=4m",
            "--entrypoint=python3",
            image_id,
            "-I",
            "-B",
            "-c",
            PROBE,
        ]
        try:
            result = subprocess.run(
                cmd,
                input=json.dumps(sample),
                capture_output=True,
                text=True,
                check=True,
                timeout=30,
            )
        except subprocess.TimeoutExpired:
            subprocess.run(
                ["docker", "rm", "-f", name],
                check=False,
                capture_output=True,
                timeout=15,
            )
            raise
        checks = json.loads(result.stdout)
        if set(checks) != CHECKS or not all(v is True for v in checks.values()):
            raise ValueError(f"worker isolation probe failed {checks}")
    return {"image": image_id, "workers": 2, "checks": checks}
