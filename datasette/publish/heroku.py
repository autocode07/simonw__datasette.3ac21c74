from datasette import hookimpl
import click
import json
from subprocess import call, check_output

from .common import (
    add_common_publish_arguments_and_options,
    fail_if_publish_binary_not_installed,
)
from ..utils import temporary_heroku_directory


@hookimpl
def publish_subcommand(publish):
    @publish.command()
    @add_common_publish_arguments_and_options
    @click.option(
        "-n",
        "--name",
        default="datasette",
        help="Application name to use when deploying",
    )
    def heroku(files, metadata, extra_options, branch, template_dir,
        plugins_dir, static, install, version_note, title, license, license_url,
        source, source_url, name):
        """Deploy Datasette application to Heroku"""
        fail_if_publish_binary_not_installed("heroku")

        with temporary_heroku_directory(
            files,
            metadata,
            extra_options,
            branch,
            template_dir,
            plugins_dir,
            static,
            install,
            version_note,
            title,
            license,
            license_url,
            source,
            source_url,
        ) as heroku_dir:
            # Create a new Heroku app or use an existing one
            try:
                app_name = check_output(["heroku", "create", name]).decode("utf-8").strip()
            except Exception:
                # If app already exists, just use the specified name
                app_name = name

            # Set Python buildpack
            call(["heroku", "buildpacks:set", "heroku/python", "-a", app_name])

            # Deploy to Heroku
            call(["heroku", "git:remote", "-a", app_name])
            call(["git", "add", "."], cwd=heroku_dir)
            call(["git", "commit", "-m", "Datasette deployment"], cwd=heroku_dir)
            call(["git", "push", "heroku", "master"], cwd=heroku_dir)

            # Open the deployed application
            call(["heroku", "open", "-a", app_name])

            click.echo(f"Deployed to: https://{app_name}.herokuapp.com")
