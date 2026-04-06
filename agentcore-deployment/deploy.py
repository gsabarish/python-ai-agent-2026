import subprocess
import base64
import boto3
import structlog
from dotenv import load_dotenv
from botocore.exceptions import ClientError

from configs.settings import load_settings

load_dotenv()

log = structlog.get_logger()
settings = load_settings()



def build_image(image_tag: str) -> None:
    op_log = log.bind(image_tag=image_tag)
    op_log.info("building_docker_image")
    subprocess.run(
        ["docker", "build", "-t", image_tag, "."],
        check=True,
    )
    op_log.info("docker_image_built")


def push_image(image_tag: str, ecr_repository_uri: str) -> None:
    op_log = log.bind(image_tag=image_tag, ecr_repository_uri=ecr_repository_uri)
    op_log.info("pushing_image_to_ecr")

    # Authenticate Docker with ECR
    ecr = boto3.client("ecr", region_name=settings.aws_region)
    try:
        token = ecr.get_authorization_token()
        auth = token["authorizationData"][0]
        registry = auth["proxyEndpoint"]
        password = base64.b64decode(auth["authorizationToken"]).decode("utf-8").split(":", 1)[1]
        subprocess.run(
            ["docker", "login", "--username", "AWS", "--password-stdin", registry],
            input=password,
            text=True,
            check=True,
        )
    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        op_log.error("ecr_login_failed", error_code=error_code)
        raise

    # Tag and push
    remote_tag = f"{ecr_repository_uri}:latest"
    subprocess.run(["docker", "tag", image_tag, remote_tag], check=True)
    subprocess.run(["docker", "push", remote_tag], check=True)

    op_log.info("image_pushed", remote_tag=remote_tag)


if __name__ == "__main__":
    import os

    ecr_repository_uri = os.environ.get("ECR_REPOSITORY_URI")
    if not ecr_repository_uri:
        raise ValueError("ECR_REPOSITORY_URI must be set in .env")

    image_tag = "ec2-incident-supervisor"

    build_image(image_tag)
    push_image(image_tag, ecr_repository_uri)

    print("\nImage pushed to ECR successfully.")
    print("Next step: deploy via AgentCore console.")
    print(f"  Image URI: {ecr_repository_uri}:latest")
