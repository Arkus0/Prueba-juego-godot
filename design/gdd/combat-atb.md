# GDD — Sistema de Combate ATB

## 1. Overview

Combate por turnos con barra de tiempo activo (ATB) inspirado en *Final Fantasy VI*.
Cada combatiente (héroes y enemigos) llena una barra ATB en función de su velocidad;
al llenarse puede ejecutar una acción. En modo "espera", el reloj se pausa mientras
un héroe elige su comando, dando control táctico sin presión de tiempo excesiva.

## 2. Player Fantasy

El jugador siente el ritmo clásico del JRPG 16-bit: leer la situación, anticipar
qué héroe actuará antes, gestionar PV/PM, explotar debilidades elementales y decidir
entre atacar, curar o defender. La party de tres roles (guerrero, maga, monje)
recompensa la coordinación.

## 3. Detailed Rules

- **Party**: 3 héroes. **Enemigos**: 1–3 por encuentro.
- **Relleno ATB**: `atb += speed * atb_speed * delta`, tope `atb_max` (100).
- Al alcanzar el tope, el combatiente actúa. Si es héroe, se abre el menú de comandos
  y el relleno global se pausa (ATB en modo espera). Si es enemigo, la IA decide.
- **Comandos del héroe**: Atacar, Magia, Objeto, Defender, Huir.
  - *Atacar*: daño físico a un enemigo.
  - *Magia*: gasta PM; daño elemental a un enemigo o curación a aliado(s).
  - *Objeto*: consume del inventario compartido (curación, daño, revivir).
  - *Defender*: reduce el daño recibido hasta el siguiente turno propio.
  - *Huir*: probabilidad de escapar según velocidad.
- Tras actuar, el ATB del combatiente vuelve a 0.
- **Victoria**: todos los enemigos derrotados → EXP y oro a los héroes vivos, posible
  subida de nivel; los héroes caídos reviven con 1 PV.
- **Derrota**: toda la party a 0 PV → Game Over.

## 4. Formulas

Todos los coeficientes provienen de `data/balance.json` (nada hardcodeado).

- **Daño físico**: `base = str * phys_atk_mult - def * phys_def_mult` (mín. 1).
  - Crítico (`crit_chance`): `base *= crit_mult`.
  - Defendiendo: `base *= defend_reduction`.
  - Varianza: `base *= rand(1-variance, 1+variance)`.
- **Daño mágico**: `base = power + magic * mag_mult - mdef * mag_def_mult` (mín. 1).
  - Debilidad elemental: `base *= 1.5`.
- **Curación**: `power + magic * heal_mult`.
- **Huida**: `p = flee_base + (spd_héroe - spd_enemigo)*0.02`, acotado a [0.1, 0.95].
- **EXP para subir**: `exp_curve_base * nivel ^ exp_curve_pow`.
- **Stat por nivel**: `base + growth * (nivel - 1)`.

## 5. Edge Cases

- Objetivo muere antes de resolver la acción → se redirige al primer enemigo vivo.
- Todos los hechizos deshabilitados por falta de PM → el submenú solo permite cancelar.
- Pluma Fénix sin aliados caídos → objetivo vacío, la acción se cancela.
- Party derrotada durante la ejecución → transición inmediata a Game Over.
- Varios combatientes listos el mismo frame → se resuelven de uno en uno por orden.

## 6. Dependencies

- `GameData` (autoload): carga balance, hechizos, objetos, enemigos y personajes.
- `GameState` (autoload): party, inventario compartido, oro, flags, retorno de escena.
- `SceneManager` (autoload): transición overworld ↔ batalla y resultado.
- `DamageFormula`, `BattleAI`, `Battler`, `Hero`: lógica de combate.

## 7. Tuning Knobs

En `data/balance.json`: `atb_speed`, `atb_max`, `phys_atk_mult`, `phys_def_mult`,
`mag_mult`, `mag_def_mult`, `heal_mult`, `variance`, `defend_reduction`, `crit_chance`,
`crit_mult`, `flee_base`, `exp_curve_base`, `exp_curve_pow`, `levelup_heal_ratio`.
En `data/characters.json` y `data/enemies.json`: stats base, crecimiento y learnsets.

## 8. Acceptance Criteria

- [ ] Las barras ATB se llenan proporcionalmente a la velocidad y se pausan al elegir.
- [ ] Cada comando (Atacar/Magia/Objeto/Defender/Huir) funciona y respeta PM/inventario.
- [ ] Las debilidades elementales aumentan el daño; Defender lo reduce.
- [ ] La victoria reparte EXP/oro y sube de nivel cuando corresponde.
- [ ] La derrota lleva a Game Over; la huida devuelve al overworld.
- [ ] Ajustar un valor de `balance.json` cambia el combate sin tocar código.
