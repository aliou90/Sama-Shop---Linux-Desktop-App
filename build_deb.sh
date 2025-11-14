#!/bin/bash

# Variables de configuration du paquet
PACKAGE_NAME="samashop"
VERSION="1.0"
ARCH="all"
DESCRIPTION="Application de gestion de Business intelligente"
MAINTAINER="Aliou Mbengue <mbengue.tech@gmail.com>"

# Chemins du paquet
BUILD_DIR="${PACKAGE_NAME}_${VERSION}"
DEBIAN_DIR="${BUILD_DIR}/DEBIAN"
BIN_DIR="${BUILD_DIR}/usr/bin"
ICON_DIR="${BUILD_DIR}/usr/share/icons/hicolor/48x48/apps"
DESKTOP_DIR="${BUILD_DIR}/usr/share/applications"
INSTALL_DIR="${BUILD_DIR}/usr/share/${PACKAGE_NAME}"
APPDATA_DIR="${BUILD_DIR}/home/$USER/.local/share/${PACKAGE_NAME}"
USERDOCUMENTS_DIR="${BUILD_DIR}/home/$USER/Documents/${PACKAGE_NAME}/factures"

# Créer les répertoires nécessaires pour le paquet
mkdir -p "${DEBIAN_DIR}"
mkdir -p "${BIN_DIR}"
mkdir -p "${ICON_DIR}"
mkdir -p "${DESKTOP_DIR}"
mkdir -p "${INSTALL_DIR}/files"
mkdir -p "${APPDATA_DIR}/database"
mkdir -p "${APPDATA_DIR}/files/img/customers"
mkdir -p "${APPDATA_DIR}/files/img/products"
mkdir -p "${USERDOCUMENTS_DIR}"

# Copier l'exécutable
cp "dist/sama_shop" "${BIN_DIR}/${PACKAGE_NAME}"

# Copier l'icône
cp "files/img/icones/logo.ico" "${ICON_DIR}/${PACKAGE_NAME}.ico"

# Copier le répertoire "files/" dans le répertoire d'installation
cp -r "files"/* "${INSTALL_DIR}/files/"

# Rendre l'exécutable exécutable
chmod +x "${BIN_DIR}/${PACKAGE_NAME}"

# Créer le fichier de contrôle (metadata du paquet DEB)
echo "Création du paquet DEBIAN: ${PACKAGE_NAME}_${VERSION}.deb .... "
cat <<EOF > "${DEBIAN_DIR}/control"
Package: ${PACKAGE_NAME}
Version: ${VERSION}
Architecture: ${ARCH}
Maintainer: ${MAINTAINER}
Description: ${DESCRIPTION}
EOF

# Créer le fichier .desktop pour l'intégration dans le menu des applications
cat <<EOF > "${DESKTOP_DIR}/${PACKAGE_NAME}.desktop"
[Desktop Entry]
Name=samashop
Comment=Application de gestion de Business intelligente
Exec=/usr/bin/${PACKAGE_NAME}
Icon=/usr/share/icons/hicolor/48x48/apps/${PACKAGE_NAME}.ico
Terminal=false
Type=Application
Categories=Graphics;Utility;
EOF

# Construire le paquet .deb
dpkg-deb --build "${BUILD_DIR}"

# Nettoyer le répertoire temporaire
rm -rf "${BUILD_DIR}"

echo "Paquet .deb créé avec succès : ${PACKAGE_NAME}_${VERSION}.deb"

