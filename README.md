# SGE: StyleHub
### Projecte del 2n Trimestre de Sistemes de Gestió Empresarial

Configuració d’un mòdul personalitzat en Odoo, utilitzant un contenidor Docker.

---

## 📌 Descripció
**perruqueria** és un mòdul desenvolupat en Odoo per digitalitzar i automatitzar la gestió d’una perruqueria.  
El sistema permet controlar servicis, estilistes, cites, duracions, solapaments, estats i clients VIP, seguint les necessitats reals de la perruqueria *StyleHub*.

---

## 🧩 Funcionalitats principals

### 🔹 Catàleg de servicis
- Nom del servici  
- Duració en minuts  
- Preu base  
- Descripció opcional  
- Imatge opcional  
- Utilitzats com a línies dins d’una cita

### 🔹 Gestió d’estilistes
- Nom  
- Actiu / Inactiu  
- Només els estilistes actius poden rebre cites

### 🔹 Cites amb múltiples servicis
Cada cita inclou:
- Client (`res.partner`)  
- Estilista (`hr.employee`)  
- Data i hora d’inici  
- Línies de servicis (One2many)  
- Preu editable per línia  
- Total automàtic  

### 🔹 Càlcul automàtic de l’hora de fi
La cita calcula automàticament l’hora de finalització sumant la duració de tots els servicis seleccionats.

### 🔹 Prevenció de solapaments
El sistema impedeix guardar una cita si l’estilista ja té una altra cita en el mateix rang horari.  
Mostra un error clar i no permet continuar.

### 🔹 Sistema d’estats
- **Borrador**  
- **Confirmada**  
- **Realitzada**  
- **Cancel·lada**

Amb botons d’acció:
- Guardar  
- Confirmar cita  
- Finalitzar treball  
- Cancel·lar  

### 🔹 Vistes avançades
- **Calendari**: blocs amb duració real  
- **Kanban**: agrupació per estat amb ordre personalitzat  
- **Llista i formulari** personalitzats  

### 🔹 Clients VIP automàtics
- Si un client té **5 cites o més en estat “Realitzada”**, el sistema:
  - Li assigna la categoria “VIP 💇🏻‍♀️⭐”
  - Mostra un distintiu visible
- Camp booleà `es_client_vip` per a condicions en vistes

---

## 🏗️ Models creats

### **perruqueria.servici**
- `name`  
- `categoria_id`  
- `preu`  
- `duracio`  

### **perruqueria.categoria.servici**
- `name`

### **perruqueria.cita**
- `estat`  
- `client_id`  
- `estilista_id`  
- `data`  
- `servicis_cita`  
- `duracio_total`  
- `hora_fi`  
- `preu_total`  

### **perruqueria.cita.servici**
- `cita_id`  
- `servici_id`  
- `preu`  
- `duracio`  

---

## ⚙️ Camps computats, Onchange i relacions

### **`perruqueria.cita`**

#### 🔹 Camps Computats (`@api.depends`)
- **`title`** → genera automàticament un títol visible en el calendari amb icones segons estat i distintiu VIP.  
- **`color_estilista`** → assigna un color automàtic al calendari segons l’estilista.  
- **`duracio_total`** → suma la duració de tots els servicis de la cita.  
- **`hora_fi`** → calcula l’hora de finalització sumant la duració total a la data d’inici.  
- **`preu_total`** → suma el preu de totes les línies de servicis.  
- **`es_client_vip`** → determina si el client és VIP segons les seues categories.

#### 🔹 Funcions Onchange
*(En el model de línies de servicis)*  
- Actualització automàtica de **preu** i **duració** quan es selecciona un servici.

#### 🔹 Accions d’Estat (botons)
- **`action_confirm`** → passa de *borrador* a *confirmada* i valida solapaments.  
- **`action_done`** → marca la cita com *realitzada* i actualitza l’estat VIP del client.  
- **`action_cancel`** → cancel·la cites confirmades.  
- **`action_save`** → guarda canvis sense alterar l’estat.

#### 🔹 Gestió Automàtica de Clients VIP
Funcions:
- **`_get_or_create_vip_category`** → crea o recupera la categoria “VIP 💇🏻‍♀️⭐”.  
- **`_update_client_vip_status`** → assigna o elimina la categoria VIP segons cites realitzades.

S’executa en:
- `create()`  
- `write()`  
- `unlink()`  
- `action_done()`  

#### 🔹 Validacions (`@api.constrains`)
- **`_check_servicis`** → obliga a tindre almenys un servici en la cita.  
- **`_check_client_overlap`** → impedeix que un client tinga cites solapades.  
- **`_check_estilista_overlap`** → impedeix que un estilista tinga cites solapades.

#### 🔹 Overrides de CRUD
- **`create()`** → recalcula VIP després de crear la cita.  
- **`write()`** → impedeix editar cites realitzades o cancel·lades (excepte canvi d’estat).  
- **`unlink()`** → recalcula l’estat VIP dels clients afectats després d’esborrar cites.

---

### **`perruqueria.cita.servici`**

#### 🔹 Relacions
- **`cita_id` (Many2one)**  
  Relaciona la línia amb la cita principal.  
  S’elimina automàticament si la cita es borra (`ondelete='cascade'`).

- **`servici_id` (Many2one)**  
  Servici seleccionat del catàleg general.

#### 🔹 Camps editables
- **`preu`** → preu aplicat en aquesta cita.  
- **`duracio`** → duració en minuts del servei dins d’aquesta cita.

#### 🔹 Funcions Onchange
- **`_onchange_servici_id`**  
  Quan es selecciona un servei:
  - Copia automàticament el **preu base**  
  - Copia la **duració base**

#### 🔹 Validacions (`@api.constrains`)
- **`_check_preu`** → impedeix preus negatius.  
- **`_check_duracio`** → impedeix duracions iguals o menors que zero.

#### 🔹 Restricció SQL
- **`unique_servici_per_cita`**  
  Garanteix que un mateix servici **no es puga afegir dues vegades** en la mateixa cita.  
  Missatge: *“No pots afegir el mateix servici més d’una vegada en una cita.”*

---

## 🚫 Restriccions generals
- No permet solapar cites del mateix estilista  
- No permet assignar estilistes inactius  
- No permet guardar cites sense línies  

---

## 🎨 Personalització
- Distintiu VIP en la fitxa del client  
- Colors personalitzats en el calendari segons l’estilista  

---

## 📦 Instal·lació
1. Copiar el mòdul a `addons/`  
2. Actualitzar la llista de mòduls  
3. Instal·lar **perruqueria**

---

## 🧪 Proves recomanades
- Crear categories i servicis
- Crear cites amb múltiples servicis
- Verificar càlcul de l’hora de fi  
- Intentar solapar cites  
- Passar per tots els estats  
- Crear més de 5 cites realitzades per a un client i comprovar VIP  


---

## 🧑‍💻 Desenvolupat per
**Carolina Agulló Martínez**  
*2n DAM – IES L’Estació (Ontinyent)*  
Projecte formatiu basat en Odoo.
