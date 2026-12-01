# Design Principle Violations in GriefPrevention

Scope: `src/main/java` at commit `d203cf3`. All line numbers refer to that commit.
Where available, the findings are cross-checked against the Designite output in `designite/designite-original/designCodeSmells.csv`.

| # | Principle | Location | Short description |
|---|-----------|----------|-------------------|
| 1 | SRP | `GriefPrevention` | Plugin main class is also the config store, command dispatcher, logger, messenger, name cache, moderation and rescue service |
| 2 | SRP | `DataStore` | Persistence class also does message localisation, soft-mutes, the banned-word list, spatial indexing and claim-resize UI |
| 3 | OCP | `ClaimPermission` + its consumers | Trust levels are hard-coded in if/else chains, fixed parameter lists and ordinal comparisons |
| 4 | DIP | `PlayerData` | Domain entity depends on the concrete plugin singleton and on `DataStore`'s internal collections |
| 5 | ADP | `me.ryanhamshire.GriefPrevention` ⇄ `com.griefprevention.visualization` ⇄ `com.griefprevention.events` | Cycles in the package dependency graph |
| 6 | DRY | `EntityDamageHandler`, `PaperKnockbackProtectionHandler` | "Which player caused this damage?" logic copied 4 times |

---

## 1. SRP violation #1: `GriefPrevention` is a god class

**File:** `src/main/java/me/ryanhamshire/GriefPrevention/GriefPrevention.java` (2,828 lines)

The Single Responsibility Principle says a class should have only one reason to change. `GriefPrevention` is the Bukkit `JavaPlugin` entry point, but it also does the following:

| Responsibility | Where |
|---|---|
| Plugin lifecycle and wiring | `onEnable()` (l. 260), `onDisable()` (l. 2494) |
| Configuration model: about 100 public mutable `config_*` fields | l. 102–230 |
| Configuration parsing and writing (`config.yml`) | `loadConfig()` (l. 348–785, ~440 lines) |
| Command handling: 37 commands in one `if / else if` chain | `onCommand()` (l. 817–2119, ~1,300 lines) |
| Logging facade | `AddLogEntry(...)` (l. 240–257) |
| Chat messaging | `sendMessage(...)` ×4 (l. 2605–2649) |
| Player name ↔ UUID resolution and caching | `resolvePlayerByName` (l. 2363), `lookupPlayerName` ×3 (l. 2398–2492), `cacheUUIDNamePair` (l. 2470) |
| Game-rule queries | `claimsEnabledForWorld` (l. 2651), `creativeRulesApply` (l. 2658), `pvpRulesApply` (l. 2702), `claimIsPvPSafeZone` (l. 2751) |
| Moderation | `banPlayer` (l. 2724), `containsBlockedIP` (l. 2683) |
| Teleport / rescue | `ejectPlayer` (l. 2567), `isPlayerTrappedInPortal` (l. 2759), `rescuePlayerTrappedInPortal` (l. 2780), `startRescueTask` (l. 2817) |

**Why this violates SRP:** each of these has its own reason to change. Adding a config option, adding a command, changing how names are cached, or changing the ban-plugin integration all mean editing this one file. Because the class is reachable everywhere through the static `GriefPrevention.instance` field (used in 25 source files), any change here can affect almost the whole code base. Designite reports *Insufficient Modularization* and *Deficient Encapsulation* (the public `config_*` fields) for this class.

**Suggested fix:** extract a `GriefPreventionConfig` class (fields plus `loadConfig`), and move each command into its own `CommandHandler` subclass. The code base already does this for `/claim` in `com.griefprevention.commands.ClaimCommand`, which is registered in `setUpCommands()` (l. 811). Further extractions would be a `PlayerNameCache`, a `Messenger` and a `PlayerRescueService`. The plugin class would then only wire these together.

---

## 2. SRP violation #2: `DataStore` does much more than storage

**File:** `src/main/java/me/ryanhamshire/GriefPrevention/DataStore.java` (1,352 lines)

`DataStore` is meant to be the abstract persistence layer for claims and player data. Its abstract hooks show this: `writeClaimToStorage`, `getPlayerDataFromStorage`, `deleteClaimFromSecondaryStorage`, `overrideSavePlayerData`, and others. Its own header comment, however, says *"singleton class which manages all GriefPrevention data (except for config options)"* (l. 61), and it really does manage nearly everything:

| Responsibility | Where |
|---|---|
| Claim / player persistence (the intended job) | abstract methods, `saveClaim`, `getPlayerData`, `deleteClaim`, … |
| **Message localisation**: reads and writes `messages.yml`, replaces color codes, formats `{0}` placeholders | `loadMessages()` (l. 1252), `getMessage()` (l. 1295) |
| **Chat moderation**: a soft-mute list stored in its own `softMute.txt` format | `loadSoftMutes()` (l. 162), `toggleSoftMute()` (l. 239), `isSoftMuted()` (l. 249), `saveSoftMutes()` (l. 260) |
| **Chat filter**: banned-word file including a hard-coded default list | `loadBannedWords()` (l. 213) |
| **Spatial index**: chunk → claims lookup | `chunksToClaimsMap`, `getChunkHash()` (l. 729), `getChunkClaims()` (l. 702) |
| **Claim business rules and UI**: checks min width/area and claim-block balance, sends chat messages, starts visualizations | `resizeClaimWithChecks()` (l. 1076–1233, e.g. `BoundaryVisualization.visualizeClaim` at l. 1199, 1226) |
| **UI tips**: picks a chat hint based on the player's permissions | `tryAdvertiseAdminAlternatives()` (l. 1236) |
| Location (de)serialisation | `locationToString()` (l. 452), `locationFromString()` (l. 466) |

**Why this violates SRP:** changing the message-file format, the chat-moderation feature, the visualization system or the resize rules all mean editing the storage class. It also defeats the purpose of making `DataStore` abstract. A second backend such as a SQL `DataStore` would inherit file-based soft-mute handling, `messages.yml` I/O and chat UI code that has nothing to do with storage. Designite flags `DataStore` for *Insufficient Modularization* and *Deficient Encapsulation*.

**Suggested fix:** split it into `MessageService` (localisation), `SoftMuteRepository`, `BannedWordsProvider`, `ClaimSpatialIndex` and a `ClaimResizeService` for rules and player feedback. `DataStore` should then contain only create/read/update/delete operations for claims and player data.

---

## 3. OCP violation: trust levels (`ClaimPermission`) are hard-coded across the code base

**Files:**
- `ClaimPermission.java` l. 72–76 (`isGrantedBy`)
- `Claim.java` l. 487–508 (`getPermissions`), l. 114 & 170 (constructors), l. 147–165
- `FlatFileDataStore.java` l. 211–217 (load), l. 244–253 (save)
- `GriefPrevention.java` l. 1107–1185 (`/trustlist`), l. 1364–1394 (`/accesstrust`, `/containertrust`, `/managetrust`)

The Open/Closed Principle says a module should be open for extension but closed for modification. `ClaimPermission` is an enum, but none of the behaviour that depends on it is attached to the enum. Instead, each trust level is spelled out by hand in many places:

```java
// Claim.java:487
public void getPermissions(ArrayList<String> builders, ArrayList<String> containers,
                           ArrayList<String> accessors, ArrayList<String> managers)
{
    for (Map.Entry<String, ClaimPermission> entry : this.playerIDToClaimPermissionMap.entrySet())
    {
        if (entry.getValue() == ClaimPermission.Build)          builders.add(entry.getKey());
        else if (entry.getValue() == ClaimPermission.Container) containers.add(entry.getKey());
        else if (entry.getValue() == ClaimPermission.Manage)    managers.add(entry.getKey());
        else                                                    accessors.add(entry.getKey());
    }
}
```

```java
// ClaimPermission.java:72
public boolean isGrantedBy(ClaimPermission other)
{
    // This uses declaration order to compare! If trust levels are reordered this method must be rewritten.
    return other != null && other.ordinal() <= this.ordinal();
}
```

**Why this violates OCP:** adding one new trust level (for example a "redstone" trust) cannot be done by extension. It requires changes to at least six places:

1. `ClaimPermission`: the new constant must go into exactly the right ordinal position, and the code comment itself says the method "must be rewritten" if levels are reordered.
2. `Claim.getPermissions`: needs a fifth output list, which changes the signature and breaks every caller.
3. Both `Claim` constructors need a fifth `List<String>` parameter. The one at l. 170 is `public` API used by add-ons, so they break too.
4. `FlatFileDataStore`: needs a new YAML key on both read and write.
5. The `/trustlist` output needs a new colour line and legend entry.
6. `onCommand` needs a new `else if` branch for the new trust command.

It is also error-prone. The final `else` in `getPermissions` silently treats any unknown level as an accessor. If a developer forgets step 2, nothing fails; the wrong trust level is simply persisted.

**Suggested fix:** return a `Map<ClaimPermission, List<String>>` instead of four output parameters, and store per-level data on the enum (YAML key, colour, command name, message). Replace the `ordinal()` comparison with an explicit `grants` relation. Adding a level would then mean adding one enum constant.

---

## 4. DIP violation: `PlayerData` depends on the concrete plugin and on `DataStore` internals

**File:** `src/main/java/me/ryanhamshire/GriefPrevention/PlayerData.java`

The Dependency Inversion Principle says high-level policy should depend on abstractions, not on concrete, low-level details. `PlayerData` holds core domain policy: claim-block accounting, claim limits and the PvP combat timeout. Yet it gets everything it needs by reaching into the global concrete `GriefPrevention` plugin object (a Bukkit `JavaPlugin`) and into the internal fields of `DataStore`:

```java
// l. 220 – loading its own state from storage
PlayerData storageData = GriefPrevention.instance.dataStore.getPlayerDataFromStorage(this.playerID);
...
if (GriefPrevention.instance.config_advanced_fixNegativeClaimblockAmounts
        && (this.accruedClaimBlocks < GriefPrevention.instance.config_claims_initialBlocks))
    this.accruedClaimBlocks = GriefPrevention.instance.config_claims_initialBlocks;
```

```java
// l. 257 – getClaims() iterates and MUTATES DataStore's package-private collections
DataStore dataStore = GriefPrevention.instance.dataStore;
for (int i = 0; i < dataStore.claims.size(); i++)
{
    Claim claim = dataStore.claims.get(i);
    if (!claim.inDataStore)
    {
        Claim remove = dataStore.claims.remove(i--);        // l. 271
        dataStore.claimIDMap.remove(remove.getID());        // l. 272
        ...
```

Other places follow the same pattern: `inPvpCombat()` (l. 129) reads `GriefPrevention.instance.config_pvp_combatTimeoutSeconds`, and `getAccruedClaimBlocksLimit()` (l. 349) reads `GriefPrevention.instance.config_claims_maxAccruedBlocks_default`.

**Why this violates DIP:**
- The entity depends on the concrete framework class `GriefPrevention extends JavaPlugin`, reached through a static global, instead of injected abstractions such as a `ClaimRepository` or a `ClaimBlockSettings` interface. The dependency is hidden: nothing in the constructor shows it.
- It goes past `DataStore`'s public interface and manipulates its internal `claims` list and `claimIDMap`. The data entity therefore performs cache cleanup that belongs to the storage layer, and it relies on how `DataStore` is implemented internally.
- As a result, `PlayerData` cannot be created or unit-tested without a fully booted plugin. Swapping the storage or config source would require editing this class.

`Claim` follows the same pattern (`GriefPrevention.instance.dataStore.getPlayerData(...)` at `Claim.java` l. 369, 390, and `...getMessage(...)` at l. 393, 416, 532). Designite flags both classes for *Deficient Encapsulation* and *Cyclic-Dependent Modularization*.

**Suggested fix:** pass the needed abstractions in through the constructor, for example a `ClaimBlockPolicy`/config interface and a `ClaimRepository` with `findByOwner(UUID)`. Move the stale-claim cleanup into `DataStore` itself.

---

## 5. ADP violation: cyclic package dependencies around the visualization subsystem

The Acyclic Dependencies Principle says the package dependency graph must have no cycles. I derived the import-level dependencies between packages from `src/main/java`, giving these edges (number = import statements):

```
me.ryanhamshire.GriefPrevention           → com.griefprevention.visualization   (9)
com.griefprevention.visualization         → me.ryanhamshire.GriefPrevention     (6)

com.griefprevention.visualization         → com.griefprevention.events          (1)
com.griefprevention.events                → com.griefprevention.visualization   (3)
com.griefprevention.events                → com.griefprevention.visualization.impl (2)
com.griefprevention.visualization.impl    → com.griefprevention.visualization   (4)

com.griefprevention.events                → me.ryanhamshire.GriefPrevention     (1)
```

The concrete class-level references that close the cycles:

**Cycle A: core ⇄ visualization**
- `me.ryanhamshire.GriefPrevention → visualization`: `PlayerData` stores a `BoundaryVisualization` field (`PlayerData.java` l. 77). `DataStore`, `BlockEventHandler`, `PlayerEventHandler` and `EquipShovelProcessingTask` call `BoundaryVisualization.visualizeClaim(...)` (e.g. `DataStore.java` l. 1199, `BlockEventHandler.java` l. 399).
- `visualization → me.ryanhamshire.GriefPrevention`: `BoundaryVisualization` imports `Claim`, `PlayerData`, `CustomLogEntryTypes` and `GriefPrevention`. It uses `GriefPrevention.instance` for the scheduler, logger and `dataStore` (l. 100, 257, 280, 306). `Boundary` imports `Claim`.

**Cycle B: visualization → events → visualization.impl → visualization**
- `BoundaryVisualization` creates a `BoundaryVisualizationEvent` (l. 145, 197, 238).
- `BoundaryVisualizationEvent.DEFAULT_PROVIDER` (`events/BoundaryVisualizationEvent.java` l. 24–31) directly creates the concrete `impl.FakeBlockVisualization` / `impl.AntiCheatCompatVisualization`. It also reads `GriefPrevention.instance.config_visualizationAntiCheatCompat`, which adds a third path back into the core package.
- `FakeBlockVisualization extends BlockBoundaryVisualization extends BoundaryVisualization`, which closes the loop.

**Why this violates ADP:** because of these cycles, the visualization packages and the core package form one large strongly-connected component, so none of them can be built, tested, released or reused on their own. A change to `PlayerData` or `Claim` can force a change in visualization, and the reverse is also true. The newer `com.griefprevention.*` packages were meant to modularise the legacy `me.ryanhamshire` code, but the cycles undo that separation. Designite independently reports *Cyclic-Dependent Modularization* for `BoundaryVisualization`, `BoundaryVisualizationEvent`, `PlayerData`, `Claim`, `DataStore` and `GriefPrevention`.

**Suggested fix:** apply the Dependency Inversion Principle to break the edges:
- Let `PlayerData` hold a small interface such as `Revertible` (defined in core or in a neutral package) instead of `BoundaryVisualization`.
- Let `BoundaryVisualization` receive the scheduler, logger and a `Function<UUID, PlayerData>` lookup by injection instead of using `GriefPrevention.instance`.
- Move the choice of default provider out of the event class, for example into a factory in the plugin's composition root, so that `events` no longer depends on `visualization.impl`.

---

## 6. DRY violation: "who is the attacking player?" logic is copied four times

The rule *"the attacker is the damager if it is a player, or the shooter if the damager is a projectile shot by a player"* is reimplemented in four places:

```java
// EntityDamageHandler.java:157–170  (handleEntityDamageEvent)
Player attacker = null;
Projectile arrow = null;
Entity damageSource = event.damager();
if (damageSource instanceof Player damager)
{
    attacker = damager;
}
else if (damageSource instanceof Projectile projectile)
{
    arrow = projectile;
    if (arrow.getShooter() instanceof Player shooter)
    {
        attacker = shooter;
    }
}
```

```java
// EntityDamageHandler.java:807–817  (onEntityDamageByEntityMonitor)
Player attacker = null;
Entity damageSource = event.getDamager();
if (damageSource instanceof Player damager)
{
    attacker = damager;
}
else if (damageSource instanceof Projectile arrow && arrow.getShooter() instanceof Player shooter)
{
    attacker = shooter;
}
```

```java
// EntityDamageHandler.java:843–864  (onVehicleDamage)
Player attacker = null;
Projectile arrow = null;
Entity damageSource = event.getAttacker();
...
    if (damageSource instanceof Player player)
    {
        attacker = player;
    }
    else if (damageSource instanceof Projectile projectile)
    {
        arrow = projectile;
        if (arrow.getShooter() instanceof Player shooter)
        {
            attacker = shooter;
        }
    }
```

```java
// com/griefprevention/platform/knockback/PaperKnockbackProtectionHandler.java:43–55
Player attacker;
if (pusher instanceof Player player)
{
    attacker = player;
}
else if (pusher instanceof Projectile projectile && projectile.getShooter() instanceof Player shooter)
{
    attacker = shooter;
}
else
{
    return;
}
```

**Why this violates DRY:** one piece of domain knowledge, how a hit is attributed to a player, has four separate representations, and three of them sit in the same class. The copies have already drifted apart in style: nested `if` versus pattern-matching `&&`, and `null` versus an early `return`. If the rule changes, every copy must be found and updated the same way. Examples of such a change would be crediting the owner of a tamed wolf, the player who lit TNT, or the thrower of an `AreaEffectCloud`. Missing one copy creates an inconsistent protection gap; for example, PvP combat-tagging and damage cancellation would disagree on who the attacker is.

**Suggested fix:** add one helper, e.g.

```java
static @Nullable Player resolveAttackingPlayer(@Nullable Entity damager)
{
    if (damager instanceof Player player) return player;
    if (damager instanceof Projectile p && p.getShooter() instanceof Player shooter) return shooter;
    return null;
}
```

Call it from all four sites. Where a site also needs the projectile, it can keep a separate `instanceof Projectile` check.

*(Another clone family of the same kind: the 4-line "link to a video demo of land claiming, based on world type" block is copy-pasted twice inside `GriefPrevention.onCommand` (l. 831–840 and 850–859), and again in `EquipShovelProcessingTask.java` l. 63–71 and `ClaimCommand.java` l. 194–202.)*
