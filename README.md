# astral-uv

<p align="center"><b>This is the snap for uv (by Astral)</b>. It is a package to easily install uv on Ubuntu, Fedora, Debian and other major Linux distributions. It is available in the Snap Store, Ubuntu Software, and a number of other applications.</p>

<p align="center"><i>"An extremely fast Python package installer and resolver, written in Rust."</i></p>

<p align="center">
<a href="https://snapcraft.io/astral-uv"><img src="https://snapcraft.io/astral-uv/badge.svg" alt="Snap Status"></a>
<a href="https://github.com/lengau/uv-snap/actions/workflows/sync-version-with-upstream.yaml"><img src="https://github.com/lengau/uv-snap/actions/workflows/sync-version-with-upstream.yaml/badge.svg" alt="Sync Version Status"></a>
<a href="https://github.com/lengau/uv-snap/actions/workflows/test-daily.yaml"><img src="https://github.com/lengau/uv-snap/actions/workflows/test-daily.yaml/badge.svg" alt="Daily Tests Status"></a>
</p>

## Install

```shell
snap install --classic astral-uv
```

([Don't have snapd installed?](https://snapcraft.io/docs/core/install))

## Features

[uv](https://github.com/astral-sh/uv) is an extremely fast Python package and project manager, written in Rust.

- **Drop-in replacement** for `pip`, `pip-tools`, `pipx`, `poetry`, `pyenv`, `twine`, and `virtualenv`
- **Comprehensive project management** with a universal lockfile (`uv.lock`)
- **Python version management** to install and switch between Python versions
- **Tool execution** via `uv tool run` / `uvx` for running CLI tools in ephemeral environments
- **Includes shell completion** for `uv` and `astral-uv.uv`

## Builds and Branches

The snap builds are run [on Launchpad](https://launchpad.net/uv-snap/+snaps). There is also a `candidate-armhf` branch which handles cross-compiling for `armhf`.

## How to contribute to this snap

Thanks for your interest! Below you find instructions to help you contribute to this snap.

The general workflow is to submit pull requests that merge your changes into the `candidate` branch here on GitHub.

### Submitting changes in a pull request

1. [Fork the repository](https://docs.github.com/en/get-started/quickstart/fork-a-repo) into your own GitHub namespace.
2. Clone your fork locally.
3. Create a branch based on `candidate`:

   ```shell
   git checkout -b my-feature-branch candidate
   ```

4. Make your desired changes and verify them locally:

   ```shell
   ./test.sh
   ```

5. Build the snap locally using Snapcraft:

   ```shell
   snapcraft pack --use-lxd
   ```

6. Commit and push changes to your fork, then open a pull request against `lengau/uv-snap:candidate`.

## Maintainers

- [@lengau](https://github.com/lengau)

## License

- uv is dual-licensed under either the Apache License, Version 2.0 or the MIT License. More information is available in the [upstream uv repository](https://github.com/astral-sh/uv) and the [licenses](licenses) directory.
