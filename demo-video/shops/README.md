# The mechanic-shop pitch film

A 92-second film in English and Spanish, shown on `/demo` and `/demo/es`. It is drawn in a
web page (`film.html`) and recorded one frame at a time, so it can be rebuilt whenever the
words change.

```
node render.mjs en        # writes web/public/demo/warrant-shops-en.mp4 and its poster .jpg
node render.mjs es
node render.mjs en --shot 4.5,21,59     # stills of those seconds, to check a change quickly
node render.mjs es --voice voz.wav      # the same film with a recorded voice under it
```

It needs Google Chrome, ffmpeg and `playwright-core`. If `playwright-core` is not installed in
this repo, point at any copy: `PLAYWRIGHT_CORE=/path/to/node_modules/playwright-core`.

**The words** live in `web/src/app/demo/copy.json`, shared with the page. Change them there
and render again. The printed one-pager is built from the same words in a separate folder
(`~/Me/01-ventures/warrant-shops`), so a change to the pitch has to be made there too.

**The scenes** and their start and end seconds are the `SCENES` list in `film.html`.

## Voice

The film has no sound and is written to be understood without it. To add a voice, record one
take per language against the timings below and pass it with `--voice`. Each line is what is
on screen at that moment.

| Seconds | English | Español |
|---|---|---|
| 0–5 | Every job done by the book. Every car booked to come back. | Cada trabajo hecho como corresponde. Cada auto de vuelta en tu taller. |
| 6–16 | Were those nuts really torqued? The wrench sends the number itself. The checklist was ticked but the step was skipped? A tick isn't accepted. A photo or a reading is. They came once and never came back? The next service is in their calendar before they leave. | ¿De verdad apretaron al torque? La llave envía el número sola. ¿La lista estaba marcada pero el paso no se hizo? Una marca no basta: se pide una foto o una medición. ¿Vinieron una vez y no volvieron? La próxima mantención queda en su calendario antes de que se vayan. |
| 16–23 | The car arrives. Plug in the reader, and the fault codes are saved to the job before anyone touches the car. | Llega el auto. Se conecta el escáner y los códigos de falla quedan guardados antes de que alguien toque el auto. |
| 24–31 | One step at a time. The phone shows the next step of your procedure and the proof it needs. Nothing to type. | Un paso a la vez. El teléfono muestra el siguiente paso de tu procedimiento y la prueba que pide. No hay que escribir nada. |
| 31–38 | The tool measures. A paired torque wrench sends its reading straight in. Measured, not written down. | La herramienta mide. Una llave de torque conectada envía su lectura directo. Medido, no anotado. |
| 39–46 | The job seals. It can't close until every step passes, and problems are flagged while the car is still on the lift. | El trabajo se sella. No se cierra hasta que todos los pasos estén aprobados, y los problemas se avisan con el auto aún en el elevador. |
| 47–54 | Next visit booked. The customer gets the record and the next service date in their calendar. | Visita agendada. Tu cliente recibe el registro y la fecha de la próxima mantención en su calendario. |
| 54–61 | Six months later the car is back, and its whole history is waiting. | Seis meses después el auto vuelve, y todo su historial lo está esperando. |
| 61–70 | From the office you see who did what, how long it took, and which steps keep going wrong. Your customer keeps a service history signed by your shop. | Desde la oficina ves quién hizo qué, cuánto demoró y qué pasos fallan seguido. Tu cliente se lleva un historial firmado por tu taller. |
| 70–78 | On newer cars the scan is part of the proof: codes before, the right procedure, no codes after. | En autos nuevos el escaneo es parte de la prueba: códigos antes, el procedimiento correcto, sin códigos después. |
| 78–86 | Start with one service. Pick a job you do every day, hand us your checklist, and your mechanics run it on their phones. | Parte con un solo servicio. Elige un trabajo de todos los días, pásanos tu lista, y tus mecánicos lo usan en sus teléfonos. |
| 86–92 | See it run on a real job. Fifteen minutes, on a call or in your shop. | Míralo funcionar en un trabajo real. Quince minutos, por llamada o en tu taller. |
