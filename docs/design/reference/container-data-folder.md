---
type: Reference
title: "A container's data folder: what is there without a volume, and what Docker does when the source is missing"
description: What a program in a Docker container sees at its data folder with and without a volume, when Docker and compose create a missing source folder or refuse it, and how four self-hosted applications tell a first start from a forgotten volume.
subject_version: "Docker Engine 29.9.3, Docker Compose 5.8.1"
valid_for: "Docker Engine 29.x, Compose 5.x"
generated:
  by: process:researching-references
  at: 2026-12-23T12:00:00+01:00
stale_after: 2027-06-23T00:00:00+00:00
status: stable
sources:
  - id: docker-bind
    title: Docker documentation, Bind mounts
    resource: https://github.com/docker/docs/blob/main/content/manuals/engine/storage/bind-mounts.md
    accessed: 2026-12-23
  - id: docker-volumes
    title: Docker documentation, Volumes
    resource: https://github.com/docker/docs/blob/main/content/manuals/engine/storage/volumes.md
    accessed: 2026-12-23
  - id: compose-services
    title: Compose file reference, services, volumes
    resource: https://github.com/docker/docs/blob/main/content/reference/compose-file/services.md
    accessed: 2026-12-23
  - id: postgres-entrypoint
    title: PostgreSQL's Docker image, docker-entrypoint.sh
    resource: https://github.com/docker-library/postgres/blob/master/docker-entrypoint.sh
    accessed: 2026-12-23
  - id: vaultwarden
    title: Vaultwarden, src/main.rs
    resource: https://github.com/dani-garcia/vaultwarden/blob/main/src/main.rs
    accessed: 2026-12-23
  - id: immich
    title: Immich documentation, System integrity
    resource: https://github.com/immich-app/immich/blob/main/docs/docs/administration/system-integrity.md
    accessed: 2026-12-23
  - id: nextcloud
    title: Nextcloud server, lib/private/legacy/OC_Util.php
    resource: https://github.com/nextcloud/server/blob/master/lib/private/legacy/OC_Util.php
    accessed: 2026-12-23
---

# A container's data folder

The server will keep its database in a folder on a volume the operator binds. This page says what the server can and cannot learn from that folder.

## Scope

- Covers: the folder as a program sees it, Docker's and compose's handling of a missing source, and what four applications check.
- Does not cover: Podman, Kubernetes, rootless Docker, or who owns a new named volume.
- Depended on by: [#443](https://github.com/pvliesdonk/whatshisname/issues/443), the server's database: `whatshisname.storage.data_folder`, `compose.yaml`, `image-check` in the `Makefile`, and the README, The data folder.

## Claims

### What a program sees

- An empty folder looks the same with a named volume, an anonymous volume, a bound folder and no volume at all: no files, and writable. [observed: `docker run` of the notebook's image as root with a shell that makes `/data` if it is missing, lists it and writes to it, 23 December 2026]
- The kernel's `/proc/self/mountinfo` does tell them apart: it had a line for `/data` in the three cases with a mount and none without. [observed: the same runs]
- Without a mount and with a read-only root (`--read-only`), the folder could not be made or written. With a bound folder it could be written. [observed: the same runs]
- When the image has no such folder, it is absent without a mount, and present when something is mounted there. [observed: `ls -d /data` in the notebook's image, and the same image with a bound folder]
- A disk that is not mounted on the host leaves its empty mount point. Bound into a container, that is an ordinary bound folder, which nothing inside the container can tell from a new one. This is reasoning from the claims above, not a run.

### A source folder that does not exist

- `docker run --volume` creates it on the host. [source: docker-bind]
- `docker run --mount type=bind` refuses, unless `bind-create-src` is given. [source: docker-bind] [observed: "bind source path does not exist"]
- Compose creates it by default, in the short form always. In the long form `bind: create_host_path: false` prevents that. [source: compose-services] [observed: with `false` the container was not started and the folder not made; with `true` it was made, owned by root]
- An empty volume is filled with what the image has at that place, unless `volume-nocopy` is set; a bind mount hides it instead. [source: docker-volumes] [source: docker-bind] So a marker file in the image does not show reliably that a volume is missing: a new volume gets a copy of it.

### What other applications do

- PostgreSQL's image takes a folder without its `PG_VERSION` file as a first start and makes a database; an existing one is left alone. [source: postgres-entrypoint]
- Vaultwarden, in a container, reads `/proc/self/mountinfo` and stops when its data folder is an anonymous volume, unless `I_REALLY_WANT_VOLATILE_STORAGE` is set. Its image declares the folder as a `VOLUME`, so without one of the operator's there is always an anonymous one. [source: vaultwarden]
- Immich writes a hidden file in each storage folder and remembers in its database that it did. When a file is missing later, it does not start. The database is elsewhere, so it can remember. [source: immich]
- Nextcloud reports an invalid data folder when its `.ncdata` file is missing. [source: nextcloud]

## Where this project departs from the subject

It follows none of the four applications above. The owner agreed on 23 December 2026 ([#392](https://github.com/pvliesdonk/whatshisname/issues/392)) to read only the folder and not the mounts: the image has no such folder and the server never makes it, so a forgotten volume shows as a missing folder. What each state of the folder means is in [Storage](../storage.md), The data folder.

## Not covered

- Which user owns a named volume that Docker makes for a folder the image lacks. The notebook's documentation is to use a bound folder.
