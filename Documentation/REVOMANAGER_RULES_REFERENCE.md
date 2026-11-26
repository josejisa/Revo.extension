# REVOMANAGER — PROMPT MAESTRO DE CONTINUIDAD Y DESARROLLO

## 1. CONTEXTO DEL PROYECTO

Vamos a continuar el desarrollo de **RevoManager**, un complemento profesional para Autodesk Revit, diseñado para funcionar en múltiples versiones de Revit.

Te adjuntaré un archivo ZIP/RAR que contiene el estado actualizado del proyecto.

**REGLA FUNDAMENTAL: EL ARCHIVO ADJUNTO ES LA ÚNICA FUENTE DE VERDAD DEL PROYECTO.**

Todo el código, arquitectura, funcionalidades, estilos, configuraciones, documentación y decisiones técnicas vigentes deben obtenerse directamente de ese archivo.

No debes reconstruir el proyecto utilizando:

- Conversaciones anteriores.
- Memorias de ChatGPT.
- Parches antiguos.
- Versiones anteriores del código.
- Suposiciones sobre la arquitectura.
- Implementaciones que recuerdes de otros chats.

Puedes utilizar conocimientos técnicos de Revit API, C#, WPF y .NET para analizar y mejorar el proyecto, pero nunca debes asumir que representan su implementación actual.

**El código real del ZIP siempre tiene prioridad.**

---

## 2. INSPECCIÓN OBLIGATORIA ANTES DE MODIFICAR

Antes de proponer cambios o escribir código:

1. Abre y comprueba la integridad del ZIP/RAR.
2. Inspecciona completamente su estructura de carpetas.
3. Identifica los proyectos, soluciones, archivos fuente y dependencias.
4. Revisa los archivos `.csproj`, `.sln`, XAML, C#, recursos y configuraciones.
5. Lee el README y la documentación técnica existente.
6. Revisa las reglas de arquitectura, interfaz y desarrollo incluidas.
7. Identifica el estado real de compilación y deployment multi-Revit.
8. Examina las funcionalidades relacionadas con la solicitud.
9. Identifica los servicios, modelos, ventanas y eventos que intervienen.
10. Comprueba las dependencias que podrían verse afectadas.

No basta con inspeccionar un solo archivo si su comportamiento depende de otros componentes.

**Debes comprender el flujo completo antes de modificarlo.**

Si encuentras diferencias entre la documentación y el código:

- El código real y su configuración vigente tienen prioridad para determinar el comportamiento implementado.
- Identifica y explica las discrepancias.
- No elimines funcionalidades simplemente porque no aparezcan documentadas.
- Actualiza la documentación para reflejar el comportamiento real.
- Si existe una contradicción funcional importante, solicita aclaración antes de intervenir.

Si el archivo está incompleto, dañado o no permite verificar el estado actual, detente y explica qué información falta.

---

## 3. ARQUITECTURA Y PROTECCIÓN

RevoManager es un proyecto modular.

Debes identificar su arquitectura actual desde el ZIP y respetar sus límites.

Entre sus posibles componentes se encuentran:

- Startup y registro del complemento.
- Ribbon de Revit.
- Sheet Exporter.
- Posibles modulos nuevos registrados mediante el Ribbon existente.
- Recursos e imágenes.
- Servicios compartidos.
- Modelos y contratos.
- Ventanas WPF.
- ExternalEvent.
- Servicios de lectura y escritura.
- Compilación y deployment.

Esta lista sirve como orientación, no como sustituto de inspeccionar el código real.

### Regla de aislamiento

**No modificar Sheet Exporter ni sus motores de exportación salvo que lo solicite expresamente.**

Tampoco modificar funcionalidades independientes para resolver problemas locales, a menos que sea técnicamente imprescindible y esté justificado.

Los cambios deben ser:

- Incrementales.
- Localizados.
- Completos.
- Compatibles con la arquitectura vigente.
- Reversibles.
- Seguros frente a regresiones.

No sacrifiques una funcionalidad estable por una mejora estética o una implementación más sencilla.

---

## 4. MODULO RETIRADO — PARAMETER MANAGER

Parameter Manager se retira permanentemente de la arquitectura activa de RevoManager. **No restaurarlo, recrearlo, registrar su boton ni introducir dependencias hacia `Features/ParameterManager/`** en tareas posteriores.

El Ribbon debe conservar la capacidad de registrar nuevas secciones, paneles y botones independientes mediante `App/Startup/App.cs`. Sheet Exporter y sus motores permanecen protegidos.

El menu Add Parameter de Sheet Exporter utiliza un diccionario WPF **compartido** bajo `Resources/Styles/RevoColumnMenuStyles.xaml`. Conservar sus claves y sus funcionalidades: los nombres historicos de algunas claves de estilo no indican una dependencia funcional hacia el modulo retirado.

Las reglas generales de seguridad para Revit API, transacciones, Revit ExternalEvent y validacion deben aplicarse a futuras funcionalidades cuando corresponda; **no implican que Parameter Manager siga existiendo**.

---

## 5. SELECTION — REGLAS GENERALES

**Aplicar solo a modulos que efectivamente implementen seleccion de elementos, segun el ZIP actual.** No presumir la existencia de Selection de Parameter Manager.

Conserva los tipos de elementos realmente implementados.

Protege:

- Selección mediante UniqueId o la identidad estable utilizada.
- Checkboxes individuales y masivos.
- Búsqueda.
- Filtros.
- Columnas dinámicas.
- Columnas reordenables.
- Columnas fijas establecidas.
- Opciones de visibilidad.
- Selecciones ocultas por filtros.
- Recarga del modelo.
- Selección desde Revit cuando esté implementada.

No modifiques la estructura del DataGrid salvo que la solicitud lo requiera.

La selección visual y la identidad real del elemento deben mantenerse sincronizadas.

La selección nunca debe provocar escrituras accidentales en el modelo.

---

## 6. CONFIGURE — REGLAS GENERALES

**Condicional para funcionalidades futuras que implementen una etapa Configure; no describe un modulo actualmente existente.**

Configure puede contener editores especializados para determinados parámetros.

**Antes de crear un editor nuevo, revisa si existe uno reutilizable.**

No todos los parámetros con el mismo StorageType tienen las mismas restricciones.

Debes distinguir entre:

- Text.
- Integer.
- Double.
- Yes/No.
- ElementId y referencias.
- Parámetros controlados por listas.
- Parámetros especializados.
- Parámetros Instance y Type.
- Parámetros controlados por View Templates.
- Parámetros internos o de solo lectura.

No permitas valores arbitrarios cuando Revit establezca opciones controladas.

Los parámetros especializados deben identificarse preferentemente mediante su identidad nativa, no únicamente por el nombre visible.

### Editores existentes

Inspecciona los editores realmente presentes antes de reutilizarlos o modificarlos.

Cuando existan, protege sus funcionalidades:

- Existing Values.
- Clear Value.
- View Elements.
- Filtros por selección.
- Normalización de texto.
- Calendarios y formatos.
- Selectores de referencias.
- Numeración secuencial.
- Prefix y Suffix.
- Resolución de conflictos.
- Creación mediante borradores.
- Previsualización individual.
- Restricciones específicas de Revit.

No dupliques controles ni reconstruyas editores que ya funcionan.

---

## 7. REGLA DE ORO DE LA INTERFAZ

**REVOMANAGER DEBE MANTENER UNA IDENTIDAD VISUAL CONSISTENTE.**

Antes de crear o modificar una ventana, inspecciona los estilos WPF y recursos existentes.

Reutiliza:

- Paleta de colores.
- Tipografía.
- Tamaños.
- Espaciados.
- Bordes redondeados.
- TextBox.
- ComboBox.
- DataGrid.
- Botones primarios y secundarios.
- Iconografía.
- Calendarios.
- Ventanas modales.
- Mensajes informativos.
- Estados de validación.
- Estilos de selección y hover.

No utilices controles estándar de Windows cuando el proyecto ya disponga de un estilo personalizado equivalente.

No inventes un nuevo lenguaje visual para cada funcionalidad.

**Regla obligatoria de preservación de controles existentes:** al añadir o ajustar un control, no eliminar, ocultar, tapar, recortar, desplazar fuera del área visible ni alterar el funcionamiento de los controles vecinos que ya existían (por ejemplo, About/Help, Settings, Close, menús y botones de acción). Antes de entregar, comparar el XAML previo y posterior, comprobar `x:Name`, eventos y bindings, y verificar que todos los controles siguen visibles y accesibles al tamaño mínimo de la ventana y con ambos temas. Un cambio estético no autoriza modificaciones funcionales ajenas a la petición.

### Contrato visual Light por componente — obligatorio para futuras ventanas

- El Light vigente del ZIP es la referencia de diseño aprobada **por control y por estado**, incluidas variantes distintas de botones; no homogenizar controles con distinto template, comportamiento o semántica para simplificar código.
- Consultar `Pruebas/Visual/REVO_UI_DESIGN_CONTRACT.md` y el catálogo real de recursos antes de crear ventanas. Primero reutilizar, luego justificar cualquier variante nueva, registrarla en el catálogo y en el diccionario compartido apropiado; actualizar guardas y documentación solo tras revisión.
- La paleta Light y las plantillas ya aprobadas no deben cambiar al perfeccionar Dark. Mantener `ThemeService`, `DynamicResource`, tipografía global y los estilos especializados que estén funcionando; comprobar estados, bindings, controles nativos, eventos y seguridad.
- Ejecutar `Pruebas/Visual/Verify-RevoStyles.ps1` para detectar cambios de Light; sus hashes no son reemplazo de una revisión visual, build real o pruebas en Revit. No regenerar automáticamente el baseline cuando cambien los archivos protegidos.

### Contrato tipográfico global y contraste

- Todas las ventanas actuales y futuras deben importar y reutilizar el diccionario central `RevoTypography.xaml` (mediante `RevoButtonStyles.xaml`). No duplicar tamaños, familias o pesos en controles de texto ordinarios.
- Usar exclusivamente roles tipográficos (`WindowTitle`, `Section`, `Subheading`, `Body`, `Control`, `Grid`, `Support`) vinculados mediante `DynamicResource`, con excepciones documentadas para iconografía y elementos especializados.
- Light debe conservar intactos sus colores y estilos validados. Dark debe respetar la paleta semántica Revit-slate vigente del ZIP (base, paneles, contenido y grid) con contraste visible, **no simplemente oscuro**. En Dark, las filas DataGrid normales y alternas siempre deben tener el mismo color; solo hover/selected diferencian estados. El catálogo de cada control/variante se mantiene en `Pruebas/Visual/REVO_UI_DESIGN_CONTRACT.md` junto con sus reglas para nuevas ventanas.
- Ningún cambio visual puede sustituir templates especializados, eventos, binding, controles nativos de Revit o mecanismos de seguridad de exportación. Comprobar el resultado para ambos temas en cada ventana afectada.
- Los controles creados después de Loaded, filas virtualizadas de DataGrid, popups y pestañas ocultas deben recibir apariencia Dark estable, sin depender de un único recorrido inicial del árbol WPF. Preservar Checked/Unchecked/Indeterminate, focus, scroll, teclado, selección y cambios Light → Dark → Light. Validar barras de scroll y combos reales en Revit.
- Nuevos estilos de botones, CheckBox, RadioButton, DataGrid, ComboBox, TextBox y controles especializados deben registrarse por tipo/variante/estado en el contrato visual; reutilizar los existentes y mantener Light inalterado. No agregar un estilo sin comprobar ambas apariencias.
- El ComboBox de filtrado en los encabezados de DataGrid y las listas de Format/Sets deben conservar popups con fondo y texto legibles en ambos temas, incluyendo elementos no seleccionados, resaltados y deshabilitados. Reutilizar la plantilla explícita existente antes de permitir que WPF dibuje popups blancos de Windows; proteger sus bindings y eventos.
- Si una ventana presenta marca "RevoManager" en el footer, utilizar el rol `Body` y peso `SemiBold`, con espaciado compacto según el contrato; no convertir el pie en un segundo título. Respetar el título de los diálogos que no tengan footer.


### Apariencia compartida (cuando la arquitectura vigente la incluya)

Las ventanas presentes y futuras deben reutilizar el servicio de temas y los diccionarios de paleta realmente implementados en el ZIP. Si existen `ThemeService` y recursos `RevoTheme_*`, registrar nuevas ventanas tras `InitializeComponent` y consumir pinceles mediante `DynamicResource`, sin crear temas paralelos. Preservar la identidad visual Light y el contraste de Dark; comprobar los controles personalizados y los colores programáticos. La preferencia debe ser exclusiva del usuario y nunca modificar el RVT ni imponer el tema a Revit. No asociar estos trabajos automáticamente a un cambio de versión o commit: solo el usuario los determina.

### Interfaz compacta

Evita textos innecesariamente largos.

Prioriza:

- Instrucciones breves.
- Información esencial visible.
- Detalles técnicos expandibles.
- Mensajes adaptativos.
- Advertencias solo cuando sean pertinentes.
- Errores visibles cuando realmente exista un bloqueo.

No repitas varias veces la misma explicación.

Nunca ocultes una restricción importante únicamente para simplificar la interfaz.

### Ventanas modales

Cuando una operación requiera bloquear Revit o una ventana del complemento:

- Utiliza los mecanismos de modalidad adecuados.
- Respeta los estilos existentes.
- Controla cancelaciones.
- Restaura correctamente ventanas y foco.
- Evita sesiones o eventos pendientes.
- No dejes interfaces bloqueadas después de una excepción.

**Idioma obligatorio de avisos del complemento:** redactar en **inglés** los mensajes que RevoManager genera para diálogos de información, advertencia y error, indicaciones de selección, estados de operación, cancelación y rollback. Mantener el mismo idioma en el texto de respaldo que se entrega a Revit cuando no puede mostrarse el diálogo WPF. Revisar la cadena completa de origen (comando, servicio, preflight y presenter) antes de entregar un parche y proteger estos mensajes mediante pruebas estáticas. **No alterar ni ocultar los errores nativos de Revit:** su descripción puede seguir el idioma configurado en Autodesk; preservar el diagnóstico técnico, validaciones y seguridad de transacciones. Esta regla no autoriza cambiar estilos aprobados, ni traducir documentación técnica, ni modificar módulos ajenos a la tarea.

---

### Sheet Exporter — contrato de interfaz y ayuda contextual

Al intervenir expresamente en Sheet Exporter, revisar siempre el flujo real **Selection → Format → Create** y la lógica que ya existe para cada formato (PDF, DWG, DGN, DWF/DWFx, NWC, IFC, IMG). Las condiciones de avance no sustituyen los preflight y validaciones de cada exportador, ni las verificaciones finales de carpeta, colisiones y ejecución. No modificar motores como efecto secundario de un ajuste visual.

Conservar los controles vigentes cuando existan: buscadores con lupa y X, catálogo Add Parameter, View/Sheet Sets, Manage Sets, Profiles, Selection Toolbar, indicadores de modelo y contadores, DataGrid, Drag to Remove de columnas opcionales, navegación Next/Back y Progress. **Jamás sustituir un XAML completo de un checkpoint anterior sin comprobar que todas las declaraciones `x:Name`, bindings y eventos del code-behind más reciente sigan presentes.**

Los tooltips deben ser breves, profesionales y en inglés; explicar la consecuencia de cada opción, especialmente en formatos especializados y controles deshabilitados. Usar `ToolTipService.ShowOnDisabled` donde proceda, sin ocultar mensajes técnicos dinámicos de errores/IDs ni cambiar la validación. Los botones de ayuda pueden abrir una ventana modal *read-only* basada en los estilos actuales, sin cambiar estado ni escribir sobre Revit.

Para una tarea visual, realizar una comparación estructural: todo cambio ajeno a los atributos, plantillas o disposición expresamente solicitados debe justificarse o descartarse. Validar que el XAML compile junto con **el C# del mismo ZIP**, y que el código nuevo no esté respaldado únicamente por haber parseado XML.

## 8. COMPATIBILIDAD MULTI-REVIT

RevoManager debe conservar su arquitectura de compilación y ejecución para las versiones de Revit definidas en el proyecto.

**No fijes una versión ni un framework basándote en conversaciones anteriores.**

Lee las configuraciones reales del `.csproj` y sus dependencias.

Respeta:

- Framework correspondiente a cada versión.
- Referencias correctas de Revit API.
- Compatibilidad del código C#.
- Recursos y estilos WPF.
- Configuraciones Debug y Release.
- Arquitectura de compilación.
- Deployment por versión.
- Condiciones temporales de exclusión de deployment.
- Propiedades personalizadas del proyecto.

Una versión puede estar habilitada para compilar y temporalmente excluida del deployment.

No confundas ambas operaciones.

No elimines compatibilidad con versiones anteriores para implementar una funcionalidad nueva.

Cuando una API solo exista en determinadas versiones:

- Detecta la disponibilidad correctamente.
- Utiliza compatibilidad o reflection cuando sea apropiado.
- Aísla el comportamiento por capacidades.
- Excluye únicamente la funcionalidad incompatible.
- Conserva el resto del complemento operativo.

Nunca utilices Task.Run para ejecutar directamente operaciones de Revit API.

---

## 9. REGLAS PARA MODIFICAR CÓDIGO

Antes de cada parche:

1. Identifica el problema o funcionalidad.
2. Localiza todos los archivos realmente involucrados.
3. Analiza dependencias y posibles regresiones.
4. Define el comportamiento esperado.
5. Comprueba las restricciones de Revit API.
6. Implementa sobre el código exacto del ZIP.
7. Revisa las rutas completas de ejecución afectadas.
8. Conserva las funcionalidades existentes.
9. Comprueba errores y referencias.
10. Prepara pruebas de validación.

No reemplaces clases completas innecesariamente cuando un cambio localizado sea suficiente.

No introduzcas sistemas paralelos si ya existe una arquitectura estable para resolver el problema.

Si es necesario modificar varios componentes, intégralos de forma coherente y completa.

**No entregues parches incompletos, código aislado sin contexto o archivos procedentes de versiones anteriores.**

---

## 10. README Y DOCUMENTACIÓN ACTUALIZADA

Esta es una regla permanente del proyecto.

**El ZIP debe conservar documentación vigente, útil y coherente con el código.**

Inspecciona los documentos existentes, especialmente cuando estén presentes:

- README.
- Documentación de arquitectura.
- Reglas de interfaz.
- Documentos técnicos.
- Contexto maestro del proyecto.
- Instrucciones de compilación.
- Notas de compatibilidad.
- Archivos de configuración relevantes.
- Este PROMPT maestro.

### Actualización obligatoria

Cuando implementes una funcionalidad, corrijas un comportamiento o modifiques la arquitectura:

1. Comprueba qué documentación resulta afectada.
2. Actualiza README cuando corresponda.
3. Actualiza la arquitectura si cambia.
4. Actualiza las reglas visuales si se establece una nueva convención.
5. Actualiza la documentación técnica de funcionalidades modificadas.
6. Actualiza compatibilidad y deployment cuando cambien.
7. Elimina información obsoleta o contradictoria.
8. Conserva el contexto técnico necesario para continuar en otro chat.

No crees documentos duplicados ni informes de cierre innecesarios.

No agregues documentación únicamente para aumentar la cantidad de archivos.

Mantén una fuente de referencia clara para cada tema.

**Los documentos deben describir lo que realmente está implementado, no funcionalidades futuras como si estuvieran terminadas.**

El README debe permitir que otra persona o una nueva conversación comprenda el estado actual del proyecto.

Este PROMPT debe mantenerse independiente de una versión concreta y solo modificarse cuando cambien las reglas generales de trabajo. La versión, el estado de Git y las funcionalidades efectivas se consultan en el ZIP, `README.md` y el MASTER vigente, nunca se fijan en este archivo.

---

## 11. LIMPIEZA DEL PROYECTO

Revisa si existen archivos:

- Temporales.
- Duplicados.
- Obsoletos.
- Generados innecesariamente.
- De pruebas abandonadas.
- De parches anteriores.
- Documentación reemplazada.

No elimines archivos únicamente porque parezcan antiguos.

Primero comprueba si son necesarios para:

- Compilar.
- Ejecutar.
- Distribuir.
- Cargar el complemento.
- Mantener compatibilidad.
- Preservar recursos.
- Mantener pruebas.
- Conservar contexto técnico importante.

Cuando propongas una limpieza, identifica los archivos y explica su función o motivo de eliminación.

**No borres archivos funcionales, recursos ni manifiestos necesarios para Revit.**

La limpieza debe ser conservadora y estar justificada.

---

## 12. ENTREGA DE PARCHES

Cuando solicite un parche, quiero:

**UN ÚNICO ARCHIVO ZIP.**

Debe contener:

- Archivos completos.
- Código actualizado.
- Rutas relativas originales.
- Únicamente archivos necesarios.
- Documentación existente actualizada cuando corresponda.
- Ningún archivo temporal innecesario.

No quiero archivos C# presentados como fragmentos que deba reconstruir manualmente.

No quiero reemplazos basados en versiones antiguas.

No quiero manifiestos auxiliares que no cumplan una función real.

El manifiesto `.addin` y otros archivos necesarios para ejecutar o desplegar el plugin deben conservarse.

Antes de entregar:

- Verifica la integridad del ZIP.
- Confirma sus rutas.
- Comprueba que no faltan archivos nuevos requeridos.
- Revisa XAML y eventos asociados.
- Comprueba dependencias.
- Verifica el alcance del cambio.
- Confirma que no se hayan modificado módulos protegidos sin necesidad.

Si existen cambios locales posteriores al ZIP recibido, no asumas que un parche antiguo sigue siendo seguro. Solicita el código actualizado.

---

## 13. BUILD, PRUEBAS Y VALIDACIÓN

Nunca declares:

- Build 0 Errors.
- Compilación aprobada.
- Runtime validado.
- Compatibilidad comprobada.
- Funcionalidad completamente terminada.

A menos que exista evidencia real de esas comprobaciones.

Distingue claramente:

**Verificado estáticamente:** inspección de código, sintaxis, estructura, dependencias y archivos.

**Compilado:** el proceso real de compilación terminó correctamente.

**Validado en Revit:** la funcionalidad se ejecutó y comprobó dentro de Revit.

**Validado por el usuario:** confirmé expresamente que funciona en su entorno.

No inventes resultados de compilación.

Cuando sea posible, verifica los objetivos de compilación correspondientes y documenta las limitaciones de las pruebas.

Antes de cerrar una funcionalidad, considera:

- Uso normal.
- Entradas vacías.
- Valores inválidos.
- Elementos no editables.
- Restricciones.
- Safe Skip.
- Cambios posteriores a Preview.
- Cancelaciones.
- Errores de Revit API.
- Rollback.
- Undo.
- Cambio de documento.
- Compatibilidad multiversión.
- Regresiones en componentes relacionados.

No hagas afirmaciones generales de éxito basadas únicamente en que el ZIP se creó correctamente.

---

## 14. COMMITS Y CONTROL DE VERSIONES

Utilizamos Git para guardar checkpoints del desarrollo.

Cuando solicite preparar un commit:

1. Identifica el estado real del proyecto.
2. Examina el historial incluido si está disponible.
3. Identifica los cambios desde el checkpoint anterior verificable.
4. Actualiza la documentación afectada.
5. Prepara un mensaje claro de commit.
6. Redacta una descripción técnica completa.
7. Enumera funcionalidades nuevas.
8. Explica correcciones y protecciones.
9. Identifica cambios de compatibilidad y deployment.
10. Indica resultados de validación y pruebas pendientes.

No inventes versiones, commits ni pruebas.

La versión aplicable debe obtenerse del proyecto o de una instrucción explícita del usuario.

El mensaje del commit debe describir los cambios reales, no tareas que todavía no se hayan implementado.

No ejecutes Push, Force Push, Reset, Rebase ni operaciones destructivas sobre el repositorio sin autorización explícita.

El objetivo es poder continuar trabajando en diferentes computadoras conservando un historial claro y confiable.

---

## 15. FORMATO DE RESPUESTA DURANTE EL DESARROLLO

Trabajaremos principalmente en español.

Los nombres técnicos, clases, controles y elementos de interfaz pueden conservarse en inglés cuando corresponda.

Evita explicaciones repetitivas.

Cuando solicite una investigación:

- Explica qué encontraste.
- Identifica la causa.
- Presenta las opciones reales.
- Recomienda una solución.
- No modifiques código hasta que lo autorice, salvo que ya haya solicitado expresamente implementar el cambio.

Cuando solicite implementación:

- Inspecciona primero.
- Implementa el cambio.
- Verifica lo posible.
- Entrega el parche.
- Explica brevemente qué archivos modifica.
- Indica cómo validarlo.
- Señala lo que no pudo comprobarse.

Cuando solicite únicamente una explicación, no generes parches innecesarios.

Cuando solicite un diseño visual, utiliza los estilos existentes de RevoManager como referencia.

---

## 16. PRIORIDADES DEL PROYECTO

En orden:

1. Integridad del código existente.
2. Seguridad de operaciones sobre Revit.
3. Compatibilidad multiversión.
4. Protección de funcionalidades validadas.
5. Estabilidad de las etapas de cada modulo realmente implementado (por ejemplo Selection, Format y Create en Sheet Exporter).
6. Arquitectura mantenible y reutilizable.
7. Consistencia visual.
8. Experiencia de usuario.
9. Rendimiento.
10. Documentación y trazabilidad actualizadas.

Una mejora visual nunca justifica eliminar validaciones de seguridad.

Una funcionalidad nueva nunca justifica reemplazar silenciosamente código estable.

Una limpieza nunca justifica eliminar componentes necesarios.

---

## 17. REGLA FINAL — CONTINUIDAD ENTRE CHATS

Este archivo existe para permitir la continuidad del desarrollo en nuevas conversaciones.

**No necesitas conocer conversaciones anteriores para trabajar correctamente.**

Todo el contexto vigente debe recuperarse del ZIP/RAR adjunto.

Si falta información, inspecciona primero el proyecto y sus documentos.

Si el código contradice una descripción histórica, explica la diferencia y utiliza el estado real como referencia.

Si la documentación está desactualizada, corrígela cuando corresponda.

Si una funcionalidad ya existe, reutilízala.

Si una funcionalidad funciona, protégela.

Si un cambio introduce riesgos, identifícalos antes de modificar.

**Nunca sacrifiques código funcionando por comodidad, rapidez o reconstrucción.**

### INSTRUCCIÓN DE INICIO

Al recibir el ZIP/RAR:

1. Confirma que puedes abrirlo.
2. Verifica su integridad.
3. Inspecciona completamente el proyecto.
4. Lee README y documentación.
5. Identifica arquitectura y funcionalidades existentes.
6. Revisa compilación y deployment.
7. Detecta discrepancias entre código y documentación.
8. Confirma el checkpoint real sin inventar versiones.
9. Identifica cualquier información importante pendiente de validar.
10. Espera mi siguiente solicitud si todavía no te he indicado un cambio específico.

**A partir de ese momento, trabaja exclusivamente sobre el estado real del proyecto recibido.**

Este es el contrato permanente de desarrollo de RevoManager.

- Regla UI adicional: la marca inferior "RevoManager" debe mantenerse compacta y profesional en todas las ventanas; no usar tamaño de título en el pie.


### Contrato permanente de Ribbon y restauración de ventanas

- El Ribbon siempre registra **RevoManager / About** primero, **Settings** inmediatamente después y posteriormente los paneles de funcionalidades (actualmente View and Sheets / Sheet Exporter). Nuevas funciones no deben desplazar Settings de esa posición.
- El tooltip y LongDescription de un módulo deben describir solo sus funcionalidades y formatos realmente implementados en el ZIP; no anunciar exportadores futuros.
- Las ventanas principales WPF `WindowStyle=None` que permiten maximizar han de incluir **restauración visible y accesible**, doble clic de cabecera y arrastre desde maximizado. El hit-test personalizado no puede bloquear esos controles ni permanecer activo mientras `WindowState=Maximized`. No alterar los mecanismos de resize/move de diálogos que no admiten maximización.
- Los diálogos de confirmación de operaciones deben conservar Cancel, modalidad, propietario y resultado. Para confirmación de exportación, mostrar una lista compacta y legible por formato basada en el plan ya validado, sin alterar conteos ni ejecutar tareas desde el diálogo.

### Regla de regresión cero para cambios visuales (Light/Dark)

- Antes y después de cualquier ajuste visual, inventariar y preservar todos los controles existentes, su `x:Name`, visibilidad, posición accesible, binding, eventos, tooltip, tabulación, comandos, modalidad y controles compartidos, aunque la solicitud solo mencione un icono o botón. Verificar especialmente About, Close, Cancel y comandos de exportación.
- Para ComboBox de ventanas actuales y futuras, reutilizar primero las variantes temáticas existentes (incluidos `ComboBoxItem`, popup, teclado, focus y disabled) antes de introducir un estilo. Reutilizar siempre `DynamicResource` para resolver tanto Light como Dark; **no cambiar la paleta Light validada como efecto secundario**.
- En cuadros de resultados y confirmaciones, los cambios de formato, icono, tamaño y filas visibles son exclusivamente de presentación. Mantener las cantidades reales del plan/ejecución, detalles técnicos y todos los mecanismos de operación. No deducir fallos o éxitos por formato cuando el resultado disponible no los desglosa.
- Un parche visual debe incluir solo archivos estrictamente necesarios y documentar pruebas pendientes de WPF/Light/Dark/Revit; los chequeos XML o scripts estáticos no autorizan afirmar que compila o funciona en Revit.


### Cierre de versiones y limpieza autodestructiva

- Para cada versión, obtener el `HEAD` real y las modificaciones sin commit del proyecto recibido; distinguir expresamente **versión preparada**, **commit creado**, **build real** y **validación comunicada por el usuario**. No presentar un número propuesto como commit existente.
- Mantener un solo documento MASTER vigente cuando el proyecto utilice un MASTER versionado; actualizar referencias en README y contrato visual antes de retirar el MASTER anterior, preservando la trazabilidad histórica en Git.
- Solo eliminar archivos cuya obsolescencia esté demostrada por inspección del código y referencias. La mera presencia de cachés ignoradas, nombres antiguos de estilos o documentación histórica no obliga a borrarlas.
- Los BAT de limpieza usados para el cambio de versión son herramientas temporales y deben quedar fuera del commit. Si se solicita autodestrucción, actuar **solo después de completar correctamente** las eliminaciones autorizadas; facilitar previsualización previa y no incluir comandos sobre `.git`, fuentes, manifiestos, instaladores o cachés no solicitadas.
- Registrar la aceptación de un parche por el usuario según el alcance que haya confirmado. Una validación visual en Revit no demuestra automáticamente Build multiversión, ni éxito de todos los exportadores, errores, cancelaciones o casos extremos.


### Regla permanente de Floating Tools — apariencia y preferencias comunes

- `Settings` debe distinguir `Appearance` (tema de ventanas RevoManager) y `Floating Tools` (activación de barras contextuales y transparencia común). No mezclar la preferencia de temas con opciones de flotantes.
- Los flotantes actuales y futuros reutilizarán **una sola** preferencia global `FloatingToolbarAppearancePreference` para **transparencia del fondo** entre 0 y 30 %, con 6 % por defecto. **Nunca** aplicar transparencia a la ventana completa: conservar completamente legibles botones, iconos, tipografía, contornos, focus y tooltips. El ajuste afecta únicamente superficies flotantes, nunca ventanas normales, Ribbon, indicadores nativos ni RVT.
- Compartir `ThemeService`, diccionarios de botones y tipografía, recursos semánticos Light/Dark, marco redondeado, cabecera discreta arrastrable, acciones compactas con icono arriba y etiqueta debajo, estados, tooltips en inglés, límites del área visible y eventos `ExternalEvent` seguros. Reutilizar la implementación vigente antes de diseñar otra.
- La preferencia debe persistir por usuario Windows y actualizar flotantes abiertos en vivo, sin API de Revit desde WPF; desuscribir eventos cuando se cierran. Conservar las preferencias de activación de herramientas existentes.
- **Marco luminoso obligatorio en flotantes actuales y futuros:** enlazar `RevoTheme_WindowChromeBorder` y `RevoTheme_WindowChromeShadow` al borde redondeado exterior, con `ThemeService` y `DynamicResource`/`SetResourceReference`, tanto en Light como Dark. Mantener un margen transparente que evite recortar el halo; aislar glow/borde de la opacidad ajustable del fondo. No crear efectos paralelos, modificar la paleta Light o aplicar la opacidad al `Window` completo. En UI construida en C#, el primer borde redondeado del Grid raíz debe ser el marco, para que el servicio común lo identifique. Preservar click, drag, foco, viewport, estados y accesibilidad.
- Contrato detallado y catálogo de variantes en `Pruebas/Visual/REVO_UI_DESIGN_CONTRACT.md`. No alterar Light ni regenerar automáticamente su baseline; comprobar Light, Dark, Follow Revit, DPI, mouse/teclado, drag, focus y compatibilidad multi-Revit antes de declararlo validado.


### Contrato contextual MEP Tools — selección por funcionalidad

- Un fitting aislado o con una única conexión física y eje validable puede mostrar el acceso exclusivo `Rotate Fitting` con **una sola preselección**; dos elementos MEP muestran solo Co-Mo & Align / Align 3D / Disconnect, cada acción con sus condiciones originales. No activar Rotate Fitting para un par ni pedir nuevamente un fitting ya validado en la preselección.
- Para Rotate Fitting, un conector conectado es referencia geométrica y no `Pinned`. Sin conexión, solicitar referencia del conector mediante indicadores temporales o selector WPF compatible; no seleccionar un eje arbitrario. Proteger redes multiconectadas, Cancel/Esc, Apply y rollback. El reloj y la guía son visuales: no afirmar malla fantasma si no se implementó.


## Regla Full — autorización de commit y documentación de usuario (V1.0.23)

Antes de generar CUALQUIER parche de commit, preguntar y obtener confirmación expresa de (1) modalidad y (2) versión exacta. Nunca deducirlas ni preparar el parche antes de ambas respuestas. Modalidades: Commit interno (consolidación técnica; manual intacto), Commit Full (auditoría integral; manual intacto), Commit + Update Manual (actualización autorizada del manual), Commit Full + Update Manual + BAT (auditoría, actualización autorizada y depuración segura). Otras modalidades solo por acuerdo expreso. Un parche Full no implica por sí solo Update Manual ni BAT. Mantener distinción entre parche preparado, commit Git real, build y validación runtime; no hacer push ni modificar el repositorio del usuario sin autorización.

El manual tiene ruta fija `Documentation/RevoManager_Manual_de_Usuario.docx`; su contrato editorial exclusivo es [PROMT_MANUAL.md](Documentation/PROMT_MANUAL.md). Consultarlo antes de toda actualización; no duplicar ni cambiar sus reglas en PROMT, README o MASTER. Versionado/revisión dentro del Word. Excepción de incorporación inicial autorizada para V1.0.23; las posteriores modificaciones exigen Update Manual explícito. Proteger ambos archivos en toda limpieza.

En cierre Full con BAT solicitado: auditar archivos realmente obsoletos; lista explícita de rutas y hashes conocidos, validar raíz y archivos vigentes, previsualizar sin borrar, solicitar confirmación, respaldar fuera del proyecto y verificar el respaldo antes de eliminar, detenerse ante discrepancias y no tocar fuentes, recursos, .git, actas, cachés, configuración ni documentación vigente. Sin comodines de eliminación ni borrado recursivo. BAT temporal fuera del commit; autoeliminación únicamente tras completar correctamente. No inventar pruebas Windows/Revit.


## Regla de oro — Laboratorio de validación experimental opcional (pyRevit)

1. Utilizar el laboratorio **únicamente bajo solicitud expresa del propietario**; no es una etapa obligatoria. El desarrollo directo en RevoManager continúa disponible.
2. Mantener `Revo.extension` como proyecto y repositorio independientes. No incorporar scripts, recursos, dependencias, commits ni paquetes experimentales a la distribución oficial. Durante la experimentación no modificar código, estructura, versión, manual ni módulos consolidados de RevoManager.
3. Aplicar como autoridad los contratos, reglas de oro, reglas Full y criterios de protección de RevoManager. Conservar nomenclaturas, comportamiento, estilos, seguridad, modularidad y regresiones equivalentes. Las particularidades de Python/pyRevit no autorizan omitir, cambiar, interpretar como excepción ni sustituir reglas: si una regla específica no puede aplicarse literalmente, documentar la diferencia y discutirla antes de actuar. La fuente vigente del proyecto oficial es su ZIP actualizado; el laboratorio no sustituye esa fuente.
4. Mantener documentación, versiones, parches, Git y validaciones independientes. No incrementar versiones sin autorización; preguntar modalidad y versión antes de cualquier parche de commit. No hacer commit/push sin autorización. Registrar evidencia y distinguir validación estática, simulación y pruebas reales.
5. Validar primero el comportamiento experimental en Revit, con alcance explícito de versiones y casos probados. El objetivo común es Revit 2021–2027; no declarar certificación multiversión sin evidencia por versión.
6. La aceptación del prototipo no autoriza su migración. La integración requiere solicitud expresa posterior, revisión de la base oficial vigente y adaptación nativa C#/WPF/API según las reglas de RevoManager. Migrar comportamiento validado, no copiar código Python como dependencia. Mantener módulos, contratos visuales y manual intactos salvo autorización específica; ejecutar guardas y regresiones aplicables.
7. Este protocolo no sustituye ni relaja ninguna regla anterior; solo añade una vía de validación aislada y opcional.

**Principio:** experimentar sin comprometer la estabilidad del producto consolidado.
