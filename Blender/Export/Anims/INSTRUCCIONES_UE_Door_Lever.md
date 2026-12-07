# Instrucciones Unreal: animaciones de Link "Abrir puerta" (Door) y "Palanca" (Lever)

Para pegar en el chat que tiene el contexto del proyecto (ProyectoFinal_Templo, UE 5.6.1, esqueleto limpio `Link_Clean_Test_Skeleton` en `Content/Characters/Link_Clean`). Este documento solo prepara archivos e instrucciones; Blender no toca Unreal.

Archivos en `Blender\Export\Anims\` (24 fps, esqueleto SK_Link de 216 huesos, mismo formato que `Link_JumpLand*.fbx`):

| Archivo | Qué es |
|---|---|
| `Link_Door.fbx` | Solo armature, 142 frames (5.92 s), con root motion |
| `Link_Door_Face.fbx` | Armature + mallas SKL_ de cejas/ojos/cabeza con shape keys animados (misma estructura que `Link_JumpLand_Face.fbx`) |
| `Door_Open_Ref.fbx` | Puerta animada, solo referencia visual |
| `Door_Open_Curve.csv` | Ángulo de apertura por frame (frame, tiempo s, grados) |
| `Link_Lever.fbx`, `Link_Lever_Face.fbx` | Palanca (animación anterior, 96 frames) |

---------------------------------------------------------------------

## A. Link_Door (abrir puerta con la mano derecha, sin picaporte)

### Qué hace la animación (frame = 1/24 s, desde el frame 1)
- f1–10: reposo. f10–26: sube la mano derecha abierta.
- f26: la palma toca la puerta (≈ 1.04 s). Se queda apoyada hasta f44.
- f44–62: empuja suave y Link empieza a caminar. La puerta cede y acelera.
- f62: suelta la puerta. La puerta sigue sola por inercia, con velocidad máxima ≈ f71.
- f74: Link cruza el plano de la puerta.
- f108: la puerta pasa de 90°. f118: queda en 92°.
- ~f118–137: Link frena (WalkStop) y queda en reposo hasta f142.
- Cara: cejas con esfuerzo leve durante el empuje, mirada a la mano/puerta, 5 parpadeos, boca sin tocar.
- Capa, pelo, flequillo, cola y túnica ya están horneados en los huesos. No añadir AnimDynamics ni física encima durante esta animación.

### Root motion
- El hueso `root` lleva el desplazamiento. Total: **1.85 m (185 cm) hacia adelante** de Link, y casi todo ocurre entre f45 y f118.
- En el asset de animación: activar **Enable Root Motion**.
- Reproducirla como **AnimMontage** (slot DefaultSlot, blend in/out ≈ 0.2 s).
- Con `CharacterMovement` en "Root Motion from Montages Only", la cápsula debe avanzar 185 cm en la dirección en que mira Link. Si no avanza hacia adelante, revisar la orientación del hueso `root` al importar.

### Importación (igual que las animaciones de salto)
1. Importar `Link_Door.fbx` como animación sobre `Link_Clean_Test_Skeleton`.
2. Importar `Link_Door_Face.fbx` igual que `Link_JumpLand_Face.fbx` para obtener las curvas de morph targets (cejas/ojos). Si ya existe un flujo para las `_Face`, reutilizarlo.
3. Revisar longitud = 142 frames, 24 fps.
4. Crear `AM_Link_OpenDoor` y añadir notifies:
   - f26 (1.04 s): "PalmaContacto".
   - f44 (1.79 s): "InicioApertura".
   - f62 (2.54 s): "Soltar".

### Colocación de Link respecto a la puerta (importante)
Medidas del .blend (puerta pequeña `SM_Door_Square_Small`, hueco de 1.5 m de ancho):
- El pivote de la puerta (bisagra) está a **61.12 cm del centro del hueco**.
- La bisagra queda a la **IZQUIERDA de Link**. La hoja cerrada se extiende hacia su derecha. La puerta se abre **alejándose de Link** (empujar hacia adelante).
- Punto de partida de Link: **40 cm antes del plano de la puerta** (el eje de la bisagra está en ese plano) y con su línea central **20 cm a la derecha del centro del hueco** (≈ 81 cm de la bisagra). Link mira perpendicular a la puerta.
- Link termina ≈ 1.45 m después del plano de la puerta, a 20 cm de la línea central del hueco (su derecha).
- Distancia lateral al marco al pasar: ≥ 22 cm de holgura al jamb (comprobado en Blender).

Cómo aplicarlo en Unreal:
- Un trigger o "punto de interacción" delante de cada puerta que coloque a Link (MoveComponentTo) en esa posición y orientación **antes** de reproducir el montage.
- Si la puerta del nivel tiene la bisagra al otro lado, rotar la puerta 180° sobre el centro del hueco. No espejar la animación.
- Si una puerta se abre hacia el lado contrario (empuje hacia el lado opuesto), hay que aproximar a Link por el otro lado. La animación siempre asume bisagra a la izquierda.

### Animación de la puerta (en Unreal, Timeline)
- No importar `Door_Open_Ref.fbx` como animación: es solo para comparar en un visor. Usar el `SM_Door_Square_Small` que ya existe.
- En el Blueprint de la puerta: Timeline con float track, longitud **5.917 s** (142 frames a 24 fps, mismo reloj que el montage). Arrancar el Timeline en el mismo instante en que arranca el montage.
- Salida = ángulo en grados → rotación (Yaw) de la hoja alrededor de su pivote (bisagra).
- Keys de la curva (frame → grados; usar tangentes Auto), tomadas de `Door_Open_Curve.csv`:

| Frame | Ángulo | Frame | Ángulo |
|---|---|---|---|
| 1–38 | 0 | 80 | 57.5 |
| 44 | 0.7 | 90 | 75.8 |
| 50 | 2.3 | 100 | 85.9 |
| 56 | 6.6 | 110 | 90.7 |
| 62 | 14.7 | 118 | 92.0 |
| 66 | 22.3 | 142 | 92.0 |
| 72 | 37.5 | | |

  (Tiempo en s = (frame − 1) / 24.)
- Signo del Yaw: en Blender la hoja gira +θ (antihorario visto desde arriba). Al pasar a Unreal, con el eje Y invertido, lo esperable es **+θ en Yaw**, pero **verificar visualmente**: la puerta debe alejarse de Link. Si abre hacia Link, invertir el signo.
- Opcional: iniciar el Timeline en el notify "InicioApertura" (f44, desfasando la curva 43/24 s) en vez de al comienzo del montage.
- La puerta queda abierta y no se cierra. Desactivar la colisión de la hoja al terminar si estorba al jugador.

### Verificación sugerida
1. Poner a Link y la puerta a escala 1 y reproducir el montage + Timeline.
2. Comprobar: la palma toca la puerta sin atravesarla (f26–62); la puerta se aleja de Link; Link cruza sin chocar con la hoja (f74 en adelante).
3. Si Link y la puerta no encajan en el nivel, ajustar solo la posición inicial de Link, no la animación.

---------------------------------------------------------------------

## B. Link_Lever (animación anterior: palanca de piso con las dos manos, de izquierda a derecha)

Resumen de lo que está hecho (los .blend fuente `Link_Lever.blend` y `Link_Door.blend` están en `Blender/Animations/`):
- `Link_Lever.fbx` (96 frames, 24 fps, **en el sitio, sin root motion**) y `Link_Lever_Face.fbx` (con curvas faciales). Misma estructura que `Link_JumpLand*.fbx`.
- Fases aproximadas: aproximación f1–13, agarre con ambas manos ≈ f17–20, tirón/empuje lateral de izquierda a derecha ≈ f20–50, mantiene el agarre hasta ≈ f56, suelta ≈ f56–62, recupera y vuelve a idle ≈ f62–96.
- Capa, pelo, túnica y bolsa ya vienen horneados.

Pasos en Unreal (iguales que en A):
1. Importar ambos FBX sobre `Link_Clean_Test_Skeleton`.
2. Crear `AM_Link_Lever` (slot DefaultSlot) con notifies en la toma de agarre (≈ f20) y en el final del recorrido (≈ f50). Sin root motion.
3. Animar `SM_Lever_Handle` con un Timeline sincronizado con esos notifies, moviéndola de izquierda a derecha. **Los ángulos exactos de la palanca no están en este chat.** Si hacen falta, pedirlos desde `Link_Lever.blend` y no inventar los valores.
4. Colocar a Link con la palanca entre sus manos, delante de ella, antes de reproducir el montage.
5. Aplicar el flujo de la palanca: la palanca abre puertas o enciende antorchas (lógica de puzzle).

---------------------------------------------------------------------

## C. Pendiente para el ABP/Blueprint de Link
- Entrar al montage de puerta o palanca desde Idle/Walk/Run y volver a Idle al terminar.
- Bloquear el movimiento del jugador mientras dura el montage.
- Fluidez entre estados al mismo nivel que las demás animaciones.
- Un único commit al terminar todas las animaciones (salto + interacción). Los `.blend` fuente ya están en `Blender/Animations` (Git LFS).
