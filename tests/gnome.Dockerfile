# A GNOME desktop without a screen, for tests/gnome.sh: docker build --build-arg SYSTEM=ubuntu:24.04 -f tests/gnome.Dockerfile tests
ARG SYSTEM=ubuntu:24.04
FROM $SYSTEM
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
    gnome-shell gnome-control-center gsettings-desktop-schemas adwaita-icon-theme dbus dbus-x11 at-spi2-core python3-gi gir1.2-atspi-2.0 python3-pil unzip nautilus gnome-terminal >/dev/null && rm -rf /var/lib/apt/lists/* /run/systemd/seats
RUN useradd -m person
