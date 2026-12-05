# Manual de Instalación — Pixel-Gear

Guía técnica para instalar, configurar y ejecutar **Pixel-Gear** en entorno local con **Visual Studio Code**, **Python (`venv`)** y **XAMPP (MySQL / phpMyAdmin)**, además de las pautas de despliegue[cite: 1, 4].

## 1. Requisitos del Sistema
* Sistema operativo: Windows 10/11, Linux o macOS
* Python 3.10 o superior (`pip` y `venv`)
* XAMPP con servicios **Apache** y **MySQL** (puerto `3306`) y **phpMyAdmin**
* Editor de código: Visual Studio Code
* Git para control de versiones

## 2. Preparación del Entorno Virtual y Dependencias
1. Abre la terminal en la raíz del proyecto (`Pixel-Gear`).
2. Crea y activa el entorno virtual:
   ```bash
   python -m venv venv
   venv\Scripts\activate