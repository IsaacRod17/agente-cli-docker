import docker
import os
from typing import List, Optional

class DockerManager:
    def __init__(self):
        try:
            self.client = docker.from_env()
        except Exception as e:
            print(f"Error connecting to Docker: {e}")
            self.client = None

    def run_tests(
        self,
        image_name: str,
        command: List[str],
        file_path: Optional[str] = None
    ) -> str:
        if not self.client:
            raise RuntimeError("Docker client not initialized.")

        volumes = None
        working_dir = None
        if file_path:
            file_path = os.path.abspath(file_path)
            if not os.path.isfile(file_path):
                raise FileNotFoundError(f"File to mount does not exist: {file_path}")
            volumes = {
                os.path.dirname(file_path): {
                    "bind": "/workspace",
                    "mode": "ro"
                }
            }
            working_dir = "/workspace"

        existing_containers = self.client.containers.list(
            all=True,
            filters={"name": "agente-prueba-docker"}
        )
        for existing_container in existing_containers:
            if existing_container.name == "agente-prueba-docker":
                existing_container.remove(force=True)

        container = self.client.containers.run(
            image_name,
            command=command,
            detach=True,
            remove=False,
            name="agente-prueba-docker",
            volumes=volumes,
            working_dir=working_dir
        )
        result = container.wait()
        output = container.logs().decode("utf-8", errors="replace")
        exit_code = result.get("StatusCode")
        if exit_code != 0:
            raise RuntimeError(
                f"Container exited with code {exit_code}.\n{output}"
            )
        return output
