build(docker): switch the runtime image to Debian slim

Moves both stages from Alpine to the Debian slim Node image to avoid musl DNS resolution issues seen in the cluster, and runs the app under tini so signals reach Node and zombie processes are reaped. The image stays pinned by digest and runs as a non-root user.
