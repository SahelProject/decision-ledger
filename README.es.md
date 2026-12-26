# Decision Ledger (registro de decisiones)

**Una skill para Claude que te ayuda a decidir y luego comprueba si acertaste.**

[English](README.md) · [العربية](README.ar.md)

Le pides consejo a una IA y responde con seguridad. Meses después, nadie lo revisa. Esta skill termina cada decisión con una predicción que tiene fecha y nivel de confianza, y después la recupera para revisarla. Con suficientes decisiones, verás hasta qué punto puedes fiarte de tu criterio.

## Qué obtienes

- **Afirmaciones separadas** en hechos, suposiciones y opiniones. Los hechos necesitan una fuente.
- **El punto de giro:** el dato que cambiaría la respuesta y la forma más barata de comprobarlo.
- **Una recomendación**, con el mejor argumento en contra.
- **Un registro local:** un archivo de texto en tu ordenador y un pequeño script de Python sin dependencias que no se conecta a internet.
- **Recordatorios:** un archivo de calendario para cada fecha de revisión.
- **Una puntuación y una página:** tu confianza comparada con lo que pasó de verdad, en un archivo HTML que funciona sin conexión.
- **Sin reescribir el pasado:** puedes corregir una entrada hasta su fecha de revisión y se guardan los valores anteriores.

![Página con un gráfico y una tabla de decisiones](docs/page.png)

*Datos de ejemplo.*

## Instalación

**Claude Code**

```bash
git clone https://github.com/SahelProject/decision-ledger ~/.claude/skills/decision-ledger
```

**App de Claude:** descarga [`decision-ledger.skill`](https://github.com/SahelProject/decision-ledger/raw/main/dist/decision-ledger.skill) y súbelo como skill, si tu plan u organización lo permite. Allí los archivos pueden no conservarse entre chats, así que Claude te entrega el registro para que lo guardes y lo adjuntes la próxima vez.

El script necesita Python 3.9 o posterior. En Windows, escribe `python` en lugar de `python3`.

## Uso

- «Ayúdame a decidir: ¿subo los precios ahora o en verano?»
- «Registra esta decisión.»
- «¿Qué decisiones toca revisar?»
- «¿Qué tal son mis predicciones?»

## Pruebas

El script del registro tiene pruebas automáticas en Windows y Linux. Si quieres comparar la skill con Claude sin ella, en [evals](evals/README.md) hay diez decisiones de ejemplo y un método de evaluación a ciegas. Se agradecen los resultados de otras personas.

## Límites

- Con menos de 10 predicciones cerradas, la puntuación es casi ruido.
- No es asesoramiento médico, legal ni de inversión. En esos temas ordena datos y preguntas; la decisión es tuya y de un profesional.
- El registro es texto sin cifrar. No guardes secretos en él ni lo subas a un repositorio público.

## Créditos

La inspiración viene de [LLM Council, de Andrej Karpathy](https://github.com/karpathy/llm-council), y de las skills basadas en él. El proceso, el texto y el código de este proyecto se escribieron aparte.

Creado por [Sahel Yahya](https://sahelproject.es). [Licencia MIT](LICENSE).
