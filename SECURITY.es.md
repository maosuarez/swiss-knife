# Política de seguridad

[English](SECURITY.md) | **Español**

## Versiones con soporte

Solo la última versión de `main` recibe correcciones de seguridad. Actualiza antes de reportar un problema.

## Reportar una vulnerabilidad

**No abras un issue público.** Usa uno de estos canales:

- Escribe a `maosuarezbarrer@gmail.com` con el asunto `[SECURITY] Swiss Knife`.
- El [reporte privado de GitHub](https://github.com/maosuarez/swiss-knife/security), si está disponible.

Incluye la herramienta y la versión afectadas, los pasos para reproducir el problema, su impacto y una propuesta de solución si la tienes.

Nuestro objetivo es:

- Confirmar que recibimos tu reporte en 48 horas.
- Darte una primera evaluación en 7 días.
- Corregir las vulnerabilidades críticas confirmadas en 14 días.

Mantén los detalles en privado hasta que se publique la corrección.

## Qué reportar

**Son problemas de seguridad:**

- Leer o escribir archivos distintos de los que pidió el usuario, o fuera de `KNIFE_ALLOWED_DIRS` en el servidor MCP
- Ejecutar comandos a través del nombre de un archivo o de un argumento
- Exponer contraseñas, claves o datos personales
- Enviar datos a internet sin avisar
- Manejar de forma insegura archivos que no son de confianza
- Una vulnerabilidad grave en una dependencia

**Van en un [issue normal](https://github.com/maosuarez/swiss-knife/issues):** los problemas de uso, la lentitud, las funciones que faltan, los errores en la documentación y la debilidad conocida de los cifrados clásicos.

## Limitaciones conocidas

- **`crypto` no protege secretos.** Los cifrados clásicos son educativos y Base64 no es un cifrado.
- **`crypto` no verifica la firma de los JWT.** Solo muestra su contenido.
- **`texts --redact` puede pasar datos por alto.** Revisa el resultado antes de compartirlo.
- **`rembg` y `transcribe` descargan modelos** de terceros la primera vez.
- **`transcribe --engine google` envía el audio a Google.** El motor predeterminado, Whisper, funciona en tu equipo.
- **Con Claude, lo que devuelve una herramienta sale de tu computador.** Consulta [MCP.es.md](MCP.es.md).

## Recomendaciones

- Mantén actualizados Swiss Knife, ffmpeg y los demás componentes.
- En el servidor MCP, permite solo las carpetas que necesites.
- Ten cuidado con los archivos de origen desconocido.
