# Procedimiento de Diagnóstico — Prensa Hidráulica Industrial

**Equipo:** Prensa hidráulica de 200 toneladas  
**Modelo (ejemplo):** PH-200T  
**Área:** Línea de estampado — Planta de manufactura  
**Revisión:** 1.0  
**Fecha:** 2026-03-24  

---

## 1. Objetivo

Establecer los pasos sistemáticos para diagnosticar fallas en la prensa hidráulica PH-200T, minimizando tiempos de paro y garantizando la seguridad del personal de mantenimiento.

---

## 2. Alcance

Aplica a los técnicos de mantenimiento mecánico, eléctrico e hidráulico responsables de la prensa PH-200T en la línea de estampado.

---

## 3. Referencias

| Documento | Descripción |
|---|---|
| Manual OEM PH-200T | Manual del fabricante de la prensa |
| NOM-004-STPS-1999 | Sistemas de protección en maquinaria |
| Programa de Mtto. Preventivo | Calendario de intervenciones programadas |

---

## 4. Definiciones

- **Ciclo de prensa:** Secuencia completa de descenso, aplicación de fuerza y retorno del pistón.
- **Presión de trabajo:** Presión nominal del sistema hidráulico durante la operación (típicamente 250 bar para este modelo).
- **Punto muerto superior (PMS):** Posición más alta del pistón.
- **Punto muerto inferior (PMI):** Posición más baja del pistón (máxima aplicación de fuerza).

---

## 5. Equipo y herramientas necesarias

- Manómetro de verificación (0–400 bar)
- Termómetro infrarrojo
- Multímetro digital
- Pinza amperimétrica
- Medidor de vibración portátil
- Equipo de bloqueo/etiquetado (LOTO)
- EPP: guantes, lentes de seguridad, protección auditiva, calzado industrial

---

## 6. Precauciones de seguridad

1. Aplicar el procedimiento de **bloqueo y etiquetado (LOTO)** antes de cualquier intervención mecánica o hidráulica.
2. Asegurar que la prensa esté en **PMS** y los dispositivos de retención activados.
3. Despresurizar el sistema hidráulico antes de desconectar mangueras o componentes.
4. Verificar **ausencia de energía** con multímetro antes de trabajar en el tablero eléctrico.
5. Nunca colocar las manos en la zona de trabajo (entre platos) sin dispositivos de seguridad confirmados.

---

## 7. Procedimiento de diagnóstico

### 7.1 Recopilación de información inicial

| Paso | Acción | Registro |
|---:|---|---|
| 1 | Entrevistar al operador: ¿qué síntoma presenta? ¿cuándo inició? ¿hubo cambios recientes? | Anotar en orden de trabajo |
| 2 | Revisar bitácora de fallas y últimos mantenimientos preventivos | Comparar con historial |
| 3 | Consultar contadores de ciclos acumulados | Valor actual: ______ ciclos |

### 7.2 Inspección visual

| Paso | Acción | Criterio de aceptación |
|---:|---|---|
| 4 | Verificar fugas de aceite en cilindro, mangueras, conexiones y unidad hidráulica | Sin goteo ni humedad visible |
| 5 | Inspeccionar estado de mangueras y racores (grietas, abrasión, deformación) | Sin daño aparente |
| 6 | Revisar nivel de aceite hidráulico en el tanque | Entre marcas MIN y MAX |
| 7 | Observar color y transparencia del aceite (tomar muestra si es necesario) | Ámbar claro, sin partículas |
| 8 | Verificar estado de guías, columnas y casquillos (desgaste, rayaduras) | Sin rayaduras profundas ni juego excesivo |

### 7.3 Verificación hidráulica

| Paso | Acción | Criterio de aceptación |
|---:|---|---|
| 9 | Conectar manómetro de verificación en la toma de presión del sistema | — |
| 10 | Arrancar bomba hidráulica y medir presión en vacío (sin carga) | 10 ± 2 bar |
| 11 | Realizar ciclo de prueba y medir presión de trabajo máxima | 250 ± 10 bar |
| 12 | Medir tiempo de ciclo completo (PMS → PMI → PMS) | ≤ 8 segundos |
| 13 | Verificar temperatura del aceite con termómetro infrarrojo | 40–55 °C en operación estable |
| 14 | Escuchar ruidos anormales en bomba, válvulas y cilindro | Sin cavitación, golpeteo ni silbidos |

### 7.4 Verificación eléctrica y de control

| Paso | Acción | Criterio de aceptación |
|---:|---|---|
| 15 | Medir voltaje de alimentación principal (con pinza, sin abrir tablero) | 440 V ± 5 % trifásico |
| 16 | Medir corriente del motor de la bomba en las tres fases | Balanceada, ≤ valor de placa |
| 17 | Verificar funcionamiento de sensores de posición (PMS, PMI) | Señal correcta en PLC/HMI |
| 18 | Verificar funcionamiento de dispositivos de seguridad (cortina de luz, bimanual, guardas) | Detienen ciclo al activarse |
| 19 | Revisar alarmas activas e historial en el HMI/PLC | Sin alarmas no reconocidas |

### 7.5 Verificación mecánica

| Paso | Acción | Criterio de aceptación |
|---:|---|---|
| 20 | Medir vibración en el motor de la bomba (radial y axial) | ≤ 4.5 mm/s RMS (ISO 10816) |
| 21 | Verificar alineación motor-bomba (visual o con reloj comparador) | Desalineación ≤ 0.05 mm |
| 22 | Revisar acoplamientos, cuñas y tornillería de sujeción | Apretados a torque, sin juego |
| 23 | Verificar paralelismo entre platos superior e inferior | Desviación ≤ 0.10 mm en toda la superficie |

---

## 8. Tabla de fallas comunes

| Síntoma | Posibles causas | Acción correctiva |
|---|---|---|
| La prensa no desciende | Nivel de aceite bajo · Bomba dañada · Solenoide de válvula direccional quemado | Rellenar aceite · Reparar/reemplazar bomba · Cambiar solenoide |
| Presión insuficiente | Válvula de alivio desajustada · Fuga interna en cilindro · Bomba desgastada | Ajustar válvula · Cambiar sellos · Reparar bomba |
| Ciclo lento | Aceite degradado o viscosidad incorrecta · Filtro obstruido · Fuga en mangueras | Cambiar aceite · Reemplazar filtro · Reparar fugas |
| Movimiento irregular (saltos) | Aire en el sistema · Válvula proporcional sucia · Guías con desgaste | Purgar sistema · Limpiar/reemplazar válvula · Reparar guías |
| Ruido excesivo en bomba | Cavitación por nivel bajo · Filtro de succión tapado · Acoplamiento dañado | Verificar nivel · Limpiar filtro de succión · Cambiar acoplamiento |
| Sobrecalentamiento de aceite | Enfriador obstruido · Aceite contaminado · Ciclo con carga excesiva | Limpiar enfriador · Cambiar aceite · Revisar parámetros de proceso |
| Prensa no se detiene al activar seguridad | Sensor de cortina defectuoso · Relé de seguridad dañado · Cableado cortado | Reemplazar sensor · Cambiar relé · Reparar cableado — **PARO INMEDIATO** |

---

## 9. Registro de resultados

| Campo | Valor |
|---|---|
| Fecha de diagnóstico | ____/____/________ |
| Técnico responsable | ________________________ |
| Orden de trabajo N.° | ________________________ |
| Síntoma reportado | ________________________ |
| Causa raíz identificada | ________________________ |
| Acción correctiva aplicada | ________________________ |
| Refacciones utilizadas | ________________________ |
| Tiempo total de intervención | ________ horas |
| Resultado de prueba post-reparación | ☐ OK  ☐ Requiere seguimiento |
| Firma del técnico | ________________________ |
| Firma del supervisor | ________________________ |

---

## 10. Diagrama de flujo de diagnóstico

```
 ┌─────────────────────────┐
 │  Reporte de falla /     │
 │  Solicitud de servicio   │
 └────────────┬────────────┘
              ▼
 ┌─────────────────────────┐
 │  Entrevistar operador    │
 │  y revisar bitácora      │
 └────────────┬────────────┘
              ▼
 ┌─────────────────────────┐
 │  Aplicar LOTO y EPP     │
 └────────────┬────────────┘
              ▼
 ┌─────────────────────────┐
 │  Inspección visual       │
 │  (fugas, nivel, estado)  │
 └────────────┬────────────┘
              ▼
       ┌──────┴──────┐
       │ ¿Falla      │
       │ evidente?   │
       └──┬───────┬──┘
        Sí│       │No
          ▼       ▼
 ┌────────────┐  ┌─────────────────┐
 │ Corregir   │  │ Verificación    │
 │ y probar   │  │ hidráulica      │
 └─────┬──────┘  └───────┬─────────┘
       │                 ▼
       │         ┌───────────────────┐
       │         │ Verificación      │
       │         │ eléctrica/control │
       │         └───────┬───────────┘
       │                 ▼
       │         ┌───────────────────┐
       │         │ Verificación      │
       │         │ mecánica          │
       │         └───────┬───────────┘
       │                 ▼
       │         ┌───────────────────┐
       │         │ Identificar causa │
       │         │ raíz y corregir   │
       │         └───────┬───────────┘
       │                 │
       ▼                 ▼
 ┌─────────────────────────┐
 │  Prueba de operación     │
 │  post-reparación         │
 └────────────┬────────────┘
              ▼
       ┌──────┴──────┐
       │ ¿Funciona   │
       │ correctamente│
       └──┬───────┬──┘
        Sí│       │No
          ▼       ▼
 ┌────────────┐  ┌──────────────────┐
 │ Registrar  │  │ Escalar a        │
 │ y cerrar OT│  │ ingeniería/OEM   │
 └────────────┘  └──────────────────┘
```

---

## 11. Historial de revisiones

| Revisión | Fecha | Descripción del cambio | Autor |
|---|---|---|---|
| 1.0 | 2026-03-24 | Emisión inicial del procedimiento | Mantenimiento Industrial |
