# 4th Edition Errata and FAQ（v4.2 规则配套勘误）

> 来源：https://docs.google.com/document/d/14-ayybFhvNdfo_IjsbNI0UDt8TXyQc9Qnxktti8Tswk/edit
> 性质：玩家整理、内容来自开发者答复与规则推导（文档自述）；与官方规则书 v4.2 同代，可作规则判例依据。
> 用途：卡面文字勘误、判定争议、DIY 强度模型参考。**不自动覆盖 json-db**，改动需按铁律逐条核。

---

Comments are enabled, please leave feedback if you feel something is explained poorly/incorrectly, or if you have any suggestions for additions.
@PastureMaster on discord for any other inquiries.


Note that this is a fan compiled document. That said, nearly all information here is based on information provided by developers of the game or comes directly from the game’s rulebook. In the few cases where developers forego providing a ruling for something, the ruling provided will be decided on by the community, and be marked with a 2.


The official rulebook can be found here: BattleCON-Web-Rulebook-v4 (Single Pages version).pdf
Character Errata and FAQ
Each character has any misprints(or clarifications) with their components listed, followed by an FAQ for that character. If the issue with a component is version specific, it will have an abbreviation of the version preceding the issue:
Dev Up = Devastation Upgrade Kit
TTS = LordHallow’s Level99 official Tabletop Simulator Mod
Unleash = Unleashed 4th edition upgrade components
V4 Trials = The V4 edition of the stand alone box Trials
Pre-Err = These issues were resolved by the official major errata that shipped alongside Empyreal Far Corners
Pre-23 = These issues were resolved by the 2023 reprint


TTS-Print MM = This indicates a mismatch between TTS and print, though the effect functionally works either way (if an effect in TTS is different, breaking functionality, it would be marked with just TTS). Print is considered the “official” version.


1 = The functionality of these changes have been confirmed by the developers, but the exact wording has not
2 = This ruling was agreed upon by the community. (this is only used for rulings where the developer choose to forego providing their own ruling)
General (affects all characters)
* Step 4 of set-up should state that players set their initial discards without knowing what their opponent is setting, then once all cards are set, reveal them simultaneously.
* The “Switch” style’s (that every character has) reveal trigger should be: “Trash Force equal to your life to…” instead of  “Spend Force equal to your life to...”
* The “Switch” style’s (that every character has) reveal trigger should say: “Attack Pair” instead of  “Attack”
* If a conditional effect appears within a trigger’s text and a previous effect of that trigger’s text is capable of fulfilling the condition, the condition only checks whether the effect has been fulfilled by the trigger’s text itself, and not things that have happened previously during the current beat. (example: Dodge’s first effect (Advance or Retreat 1-3.) is capable of allowing a character to advance past the opponent, so the “If you moved past the opponent” condition on Dodge only checks whether “you moved past the opponent” with the movement provided by Dodge)
* An unoccupied space is a space that contains no stand-ups (markers do not cause spaces to be occupied)
* If an Ante’s effect will do nothing, that Ante cannot be used.
   * Using up a Limited Ante for the beat is considered something (even if the effect of the Limited Ante has no other effect)
   * Applying an ongoing effect (that may fail) is considered something
* The rules should state that “a marker cannot end their movement in a space that contains a marker with the same name”, rather than “markers with the same name cannot occupy the same space” (markers with the same name can shift through each other, they just can’t end their movement on the same space)
* “Shift” and “Place” follow the same resolution structure as movement effects (detailed here)
   * This means that Markers cannot be “placed” into spaces where they already are
* “Recover” takes the specified trashed component they trashed, and adds it to the player’s supply
* “cause a clash” is short for: Gain “The next time you compare priorities, a clash occurs even if your priorities are not equal (except when playing with multiplayer rules or when ^ are present).”
   * Multiple “cause a clash” effects all apply to the next time priorities are compared, so having more than 1 provides no additional effects
   * Any additional effects written after “cause a clash” take effect after the next time priorities are compared (instead of being performed immediately)
* “Regain” allows a fighter to take the specified token/counter from Depletion or lost Life counters, and put it into their supply. “Regain Force” (in addition to “Gain Force”) causes the player to take Force counters from the Force counter supply, unless it is empty, in which case the player takes from outside the game and places them in their supply.  (the rulebook currently says that only tokens/counters in depletion can be regained)
* The rulebook states that character movement only happens if it is possible to completely resolve the movement. This also applies to “spend”, “use” and effects that are the cost of another effect.
   * A cost is defined as exclusively an effect that precedes a “to” (with the exception of when “to” is used to indicate a direction or location) or “for” in a sentence.
   * Each different instance of a character “spend”, “use”, or cost effect is considered a different effect even if they appear in the same sentence. This means that if multiple such effects appear in one sentence, each effect tries to be completed in its entirety even if another one has failed. (Note: Instances of movement effects written in one sentence do combine)
   * Effects that spend/use/trash(ect.) “all” of something only attempts to spend/use/trash(ect.) things that can be spent/used/trashed(ect.).
   * Note that a “spend”, “use” or cost effect does not include the effect that is conditional on the “spend”, “use” or cost (that is a different effect). This means that the “spend”, “use” or cost happens even if the conditional effect is not possible.
* If text between the rulebook and a character’s card directly contradict, the effect on the character takes precedence.
* Tokens and Counters can only be selected to be Used/Depleted if they are in a player’s supply
* Forms and Special card can only be selected to be activated if they are facedown (not active)
* Forms and Special cards can only be selected to be deactivated if they are face up (active)
* The “Other Effects and Keywords” section of the rulebook should not include “you may” in its description of Spend. Spend effects are mandatory unless stated otherwise.
* The “printed” value of a stat is the attack pair’s related stat ignoring all modifiers except for the modifier printed in the stat box of styles/bases/finishers.
* Stats that are not numerical values, such as a base with attack range “X”, where X is a space on the board, cannot have their range modified by any other effect, including printed range modifiers on styles. In this case, the Attack Range of a “Range X” attack will always be what “X” is. Note that unlike attack ranges with * in their range, Range X can be replaced by other ranges (for example, with Victor’s Lost style’s effect)
   * Non-numerical values may not be copied or compared either (copy/compare effects will fail)
   * Note that this does not apply to things like Power or Priority X, as those will always have a numeric value.
* Step 2 in the recycle portion of the rulebook should clarify that only Styles and Bases are “picked up”. 
* Step 2 in the recycle portion of the rulebook should state that only Styles and Bases move from the first discard to the second discard. Other components move through discards based on effects that their related character has.
* An attack with negative minimum range calculate its minimum range as if its range is 0 (this is also true for max range)
* Passive effects and in-time triggers have the same priority as to when they apply their effects, meaning that the rules regarding multiple in-time triggers activating at the same time also applies to passives and reactive triggers applying at that same time (the attacking player resolves theirs first and if there is no attacking player, the active player resolves theirs first)
* (4.1 Rulebook) The rulebook should state that In-time triggers interrupt and resolve during the effect that triggers them (instead of after the effect that triggered them), with the following two exceptions:
   * The In-Time trigger states “When you are Hit…” or “When you take Damage…”: in this case the In-Time trigger resolves after ALL of the triggers in the current timing (Hit or Damage) resolve
   * The In-Time trigger states “When/Whenever X would…”: in this case the In-Time trigger is resolved before the specified effect occurs
* If a player has no bases in hand when a clash would occur, instead all previously played bases this beat are returned to players hand and the beat skips directly to the Recycle step (neither player sets another base). The attack pair players currently have set is considered the player’s “attack pair” (and will be revealed, without reveal triggers activating, when it moves to discard).
* If a player has no style/base when needing to set an attack pair, the beat skips directly to the Recycle step and all Recycle triggers are ignored during this Recycle step. 
* Text that appears in “( )” on card text should be treated no differently than other text
   * If the effect in “( )” applies the exact same effect as what proceeds it, it is clarifying how the previous effect works; not applying the effect again.
* Set, Ante and Reveal steps are the first 3 steps of each beat (even though they come before the “Start of Beat” steps)
* Characters are limited by the number of components they introduce to the game (for example, Shekhtur introduces 5 Malice; she can never have more than 5 Malice). The components a character has are those depicted in an image on their unique ability card, and the styles, bases and finishers detailed on their reference cards. 
* An effect can only move/deactivate/activate unique components that were introduced to the game due to that character's presence (this matters if multiple characters with the same named components are in the game). Non-unique components (Life, Force or fighters) can be affected by any effect.
* When a Form or Special card is activated, all of its effects are applied, even if those effects were previously expended earlier in the beat. (for a Form or Special card to be activated, it needs to be deactivated, meaning the one way to get additional uses through this means is deactivating and reactivating the same Form or Special card during the same beat)2
* “This card” refers to the card that has “this card” printed on it, even if it is not the source of effect (if Switch’s reveal trigger is copied by something else, Switch is the card that is trashed by it)2
* When your finisher is removed from the game, the entire card the finisher is printed on is removed from the game
* The word “Range” is used to refer to separate things in BattleCON. To understand the difference, see the Glossary.
* The word “Attack” is used to refer to separate things in BattleCON. Sometimes it refers to all stats and effects currently affecting a character (Style, Base, Finisher, Forms, Overloads, UA…) and sometimes it refers to the “attack steps” of a beat  (Before, Hit, Damage, After). Note that effects applied by the rules of the game (like dealing damage when hitting) are not part of effects applied to a character through their cards, but are part of the “attack step”.
   * “Avoid Attacks” always is referring to avoiding being hit during the attack step
   * Effects that care about an attack’s stats are referring the stats/effects being applied to the character
   * Other instances of “attack” most likely refer to the attack step, but known exceptions will be clarified in their character specific section
* If the Fighter Style or Fighter Difficulty listed on a character’s tuck box does not match what is printed on their UA, what is printed on the UA is considered the official Fighter Style/Difficulty. For a complete list of V4 fighters, with their official styles and difficulties, see here (note that the fighter’s official Difficulty is written in the “Flight” column and the “Difficulty” column is based on fans opinions): BattleCON - Character, Flight & Difficulty List


How does “Check Range from [specified space]” work?


While determining if you hit, by default you calculate the distances in spaces from your fighter’s space to the space the opponent is in and determine if your Range includes that distance. “Check Range from [specified space]” means that you use the specified space in place of your fighter’s space during this calculation. Note that unlike when you check range from your fighter’s space, it is possible that the opponent is on the space you are calculating range from, and in this case 0 must be in your attack’s range for you to hit. 


Does “Teleport to any space” allow you to teleport to the space you are on so that you do not move?


No. Occupied spaces are ignored during movement, so you ignore the space you are sitting on (and your opponent’s spaces) when determining where you can teleport to.


Does “adjacent” include sharing the same space?


No.


If two Stat values are being compared to each other and one of them is “NA”, what happens?


During comparisons (and only comparisons), “NA” is treated as 0.


If a player that was active and already had an opportunity to activate their triggers for the current timing becomes a reactive player during the opponent’s triggers, do they get another opportunity to activate their triggers in the current timing after the new Active player concludes their activations?


No. Only the active player at the start of each timing matters when determining turn order.


Can Tokens/Counters be regained during the beat that they apply their effect?


Yes (unless an effect says otherwise). When a token/counter is used, it applies its effects for the current beat, and is immediately depleted and ready to be regained again. Note that some characters, like Hikaru, have effects printed on them that specifically prevent them from regaining a token that was used during the current beat.


If two in time triggers/passive happen at the same time, what order do they resolve in?


Outside a player’s attack, like other triggers, the active player resolves theirs first (in an order of their choosing) then the reactive player does. If multiple in time triggers happen during an attack, the attacking player resolves thier’s first, then the other player does.


Normally discarded styles/bases cycle with a player’s current attack pair (unless stated otherwise). What happens if styles/bases are discarded (due to being hit by Lixis for example) while playing a finisher (which does not cycle)?


The discarded styles/bases are placed in Discard 1 during recycle (and the things that were already in discard 1 stay in discard 1).


How do “avoid attacks at Range [specific numerical value]” interact with attacks that have a Range of “X” (specific spaces on the board rather than a numerical Range)?


“Range” in “Avoid attacks at Range [specific numerical value]” refers to the number of spaces the character with such an effect is from the origin of the attack that is attempting to hit. If the origin of the attack (by default the space of the opponent performing the attack) is within the Range that the “avoid attacks at Range [specific numerical value]” specifies, the attack does not hit, even if the attack Range does not have a numerical value itself.


Is there a minimum or maximum for stats (Priority, Power, Guard, Range)?


There is no minimum or maximum for any stat (stats can be negative numbers).
Bear in mind the following:
* negative Power is treated as 0 when determining damage (it does not heal opponents)
* A character must be dealt damage to check whether they are stunned (negative Guard does not stun a character by itself)
* When determining Attack Range, if maximum range is less than minimum range, treat the maximum range as if it is the same as minimum range (Attack Range 3~2, is treated as Attack Range 3~3)


If a reveal trigger activates, then a clash occurs, does the effects of the reveal trigger still apply after the clash?


Yes. Reveal triggers last till the end of the current beat (just like an effect from any other trigger), even if attack pairs change. This is true even if a reveal trigger was on a base that was later removed by a clash.


Does “between space X and space Y” include space X and Y?


No. “Between” does not include the spaces that are being used as reference points.


Is a marker that is on the same space as a fighter “between” that fighter and another space?


No. “Between” does not include the spaces that are being used as reference points.


If a card grants Stun Immunity, a symbol will appear in the Guard box. What is the Guard this card provides?


0. However characters with Stun Immunity cannot be stunned so this only matters if some other effect cares about the amount of Guard a card/character has.


If a character that is stunned gains Stun Immunity, are they still stunned?


Yes.


What are the requirements for two bases to “match”? (for effects like Arec’s Returning)


Bases “match” if they have the same name.


Can markers from two different players, but that share a name, share a space?


Yes.


If a trigger or Armor (that typically can only be activated once per beat) is used, then the component that provided that trigger becomes inactive, and is later activated again during the same beat, can the trigger/Armor that was already used activate again?


Yes, when a component becomes active, it applies a new instance of all of its effects.2


If a character that has 2 different effects providing them Armor, takes damage (reducing their Armor), then loses one of the effects that was providing them Armor, how do you determine the amount of Armor they have remaining?


When a character is inflicted with Damage, they lose that amount of Armor (instead of losing Health). When a character loses an effect that was providing them that Armor, they lose the Amount of Armor that effect initially provided them.


Note that Armor can never be negative, characters lose as much Armor as they have (players lose Health equal to the excess if they are losing Armor due to inflicted damage). If after losing more Armor than they have, a character receives an effect that provides them with Armor again, they gain the full amount.
Multiplayer
* The rules should clarify that when determining what opponent can be hit by an attack, “nearest” refers to the nearest fighter to the origin of the attack. A fighter sitting on the origin of the attack will always be the nearest fighter.2
* The rules should clarify that, with the exception of movement, the opponent is determined at the start of each individual effect that mentions “the opponent”. Note that Push, Pull and Chip, are short for “[apply this effect] the opponent”, and Advance and Retreat are short for “move towards/away from the opponent”, so each of those effects will determine who is the opponent again. (though remember that within Hit and Damage triggers, as well as triggers that have conditions based on being hit or avoiding hits, “the opponent” will always be the opponent that was hit or hit)2
   * “Behind” is short for “on the side of you the opponent is not on”2
   * While moving, who “the opponent” is, is checked after every time a space is entered (but the direction of the original movement remains unchanged)
   * Passive and intime triggers that mention the opponent in their condition provide an opportunity to redetermine who the opponent is each time a fighter capable of being the opponent (after redetermining) fulfills their condition (so the effect can be applied to them, or ignored if redetermined to another fighter)2
* Multiplayer rules apply whenever there are more than 2 fighters. If the number of fighters is reduced back to 2, multiplayer rules stop applying.


If a player advances past multiple opponents with Dodge, who do they avoid attacks from?


Dodge cares about the opponent you advanced past, after the advance/retreat has happened, so a player will dodge attacks of the nearest opponent that they advanced past, determined after the advance is completed.


If multiple fighters on the same team have the same priority, but some have Tie-Breaker(⏶) and others don’t, do the ones with Tie-Breaker need to attack first, or can the order still be chose?


The order can be chosen by the team.


If fighters on different teams have the same priority and neither of them have Tie-Breaker(⏶), but another fighter on one of the teams does have Tie-Breaker, is that Tie-Breaker used to break the priority tie (with the fighter that shares a team with the Tie-Breaker going first)?


Yes.


How does activation order change when a character has a “become active player” effect?


First the team of this character gains “Active Player Status”. Then, the character with this effect becomes first in player order and each other player maintains their player order relative to each other.


If a character has an “Opponents cannot Advance” effect, can an opponent of that character retreat away from an opponent on the other side of them, effectively moving towards a character (advancing) when they should not advance?


A movement is only considered an advance if its effect is written as an advance. So, “Opponent’s cannot advance” advance effects do not affect Retreats, even if those retreats are in a player’s direction.


Notably, this also applies to Advance effects. So a player affected by a “the opponent cannot advance” effect may not advance in either direction, even though that would make them move further away from an opponent.


If a player has multiple options as to who to consider “the opponent” when using a movement effect, where one would cause the movement to fail, and the other does not, does the player have to choose the opponent that would allow for their movement effect to happen?


Yes. When executing a movement effect, you must choose an option that will cause movement if able. (choosing who “the opponent” is, is part of the movement effect)


If an effect cares about who the opponent is when a character advances(or retreats) past another and changes who the opponent is, at what point does the character that advanced past the first opponent start considering the other character as “the opponent”?


The opponent is recalculated each time a character leaves a space, even if multiple spaces are left due to one movement effect.


In-time triggers related to movement using the word “would” activate before each instance of movement (leaving a space). In this case, “the opponent” is redetermined after both any In-time triggers are resolved and a character leaves a space due to that movement. 


In-time triggers related to movement without the word “would” occur at the same timing that the opponent is recalculated (when a space is entered). In this case follow rules for ordering in-time triggers with the same timing (player currently resolving a trigger in the order they choose, then the other player in the order they choose). Note that the triggering effect of entering a space should be considered to have happened until all effects that trigger off of it have resolved (if changing who the opponent is provides an additional in-trigger that did not exist when the space was entered, a space is still considered to have just been entered for that in-trigger).


If there are two opponents in a player’s attack range and on either side of them, and one of these opponents is avoiding attacks, can the opponent avoiding attack be selected to be hit (and thus the attack will not hit)?


No. You must hit an opponent if possible.2


If there are two opponents in a player’s attack range and on the same side, and the opponent closer to the origin of the attack is avoiding attacks, can the opponent further from the origin be hit?


No. Attacks can only hit the nearest opponent on either side.2


Who is considered the “Active Player” if the player with the Active Player token is eliminated (or leaves the fight for any other reason)?


“Active Player Status” is shared by an entire team, so all players on that team act as though they are an Active Player for their card effects, regardless of their player order (a team retains their active player status when the player that gave them the status is eliminated).


Note that the rule book often explains play order with the “Active Player” going first, followed by the reactive player(s). The “active player” the rule book is referring to is different from “Active Player Status” (what character effects refer to), as the rulebook uses “Active Player” to refer to the player who is first in player order (in two-player games, the player with “active player status” will always be first in player order, but in multiplayer it is possible for a character to have “active player status” but not be first in player order).
Adjenna
* (Dev Up) The upgrade kit did not come with a 6th petrification counter despite Adjenna now having 6 in her kit rather than 5. Note that once she has 5 counters and gains another, there are very few situations in which she cannot immediately win the game, so keeping track of the 6th token is usually unnecessary.


Can Pacifying cause chip damage with its When trigger when Adjenna uses a push or pull on the opponents?


Yes. The term “move” refers to Advances, Retreats, Pushes and Pulls.


Alexian
* Regal and Empire Divider’s Reveal triggers should say “Negate Power and Priority bonuses from your unique ability’s Ante effect” (instead of “.. from Chivalry”)(it is the Ante effect that spends the token then applies the bonus, the Chivalry is never used to apply its bonus) 
Alumis
* Umbral Vice should be marked as Alumis’ β Finisher (rather than α)
* The Multiplayer Rules provides an explanation as to who “the opponent” is when fighters are advancing past others, which may be useful to reference to resolve Alumis’ unique ability’s whenever trigger
Amon
* High Alert’s Start effect should say “Raise your Damage Level by Activating the next one in Sequence (White → Green → Yellow → Red).” instead of “Raise your Danger Level.” (there is a set sequence it must be raised in, in it cannot freely be increased to any level)
* The rules reference provides step by step guide to applying movement replacement effects, which may be useful to reference when applying Containment’s passive effects
* Pre-Err Both of Containment's passive should specify “Whenever an Opponent would Advance/Retreat with a single Movement effect, they Advance/Retreat 1 instead.”
.
Does Containment’s passive affect opponents teleporting 2 or more spaces away?


Yes. Even though an opponent is not entering multiple spaces, they are still “advancing” or “retreating” the distance of the teleport.
Anath
* The decision of “you may” of the final sentence of Anath’s unique ability’s Recycle trigger affects whether she “put any active aspects into Discard Pile 1” and “activate an Aspect”. She either does neither, or attempts to do both. (this prevents Anath from having more than 1 active Aspect)


Do Anath’s Aspects in discard move with her discard attack pairs in addition to moving due to her Unique Ability’s recycle trigger?


No. Only attack pairs in discards move by default during recycle. The Unique Ability’s Recycle trigger is the only thing that moves Aspects in discards. Note that this ability occurs even if attack pairs do not move during recycle (such as when a finisher is played).


The rules say “your life cannot fall below 1” prevents any damage that was not taken, but Dark Revulsion’s hit trigger says that “they still take all damage dealt.” Which is correct?


When the rules and a card contradict, follow the rules on the card. This means Anath’s opponent will fully take all the damage (for effects that care about the amount of damage dealt, like stunning), but when losing life, they will never reduce it below 1.


At what point in the movement resolution process (described in the rules reference) does Abhorent’s passive effect occur?


It happens during step 2, when Movement effects are replaced with other effects. This means that a Movement effect that otherwise would have not caused movement (due to an external limitation or a distance of 0), will still be replaced with a Chip effect.
Andrus
* Pre-Err Andrus’ unique ability should clarify that Blades in his discards are considered in his depletion as well
* The last sentence of the recycle trigger on Andrus’ unique ability should say “Put any Blade that are in depletion, but are not in your Discard piles into Discard Pile 1. (instead of “Put any Blades in Depletion into Discard Pile 1.”)2
* Twin should state “if you used” rather than “if you anted”
* Hacking should state “per Blade used this beat” rather than “per Blade anted”
* Slash’s hit trigger should state “Perform the Hit trigger of a Blade used this beat one additional time.” instead of what it currently says


Do Andus’ Blades in discard move with his discard attack pairs in addition to moving due to his Unique Ability’s recycle trigger?


No. Only attack pairs in discards move by default during recycle. The Unique Ability’s Recycle trigger is the only thing that moves Blades in discards. Note that this ability occurs even if attack pairs do not move during recycle (such as when a finisher is played).


Anya
* Theme Song’s reminder card trigger should have the When timing on the card to match the finisher (rather Whenever)


While Anya is Flying, will opponent’s range 1 attacks become range 0 attacks, making them impossible to hit?


Flying only affects maximum range. A range 1 attack really is a range 1~1 attack. In theory Flying makes the attack 1~0 range, but since Maximum range cannot fall below minimum range, the range of the attack is unaffected(it stays as a 1~1 range attack). So, Anya’s flying has no effect on ranges if the minimum and maximum ranges are the same.


Does the -1 Power when Anya becomes grounded apply only to the Ante, or all effects that make her become grounded?


The -1 Power is only part of the ante’s effect.


Kick states “Push 1. Become grounded. If you did, +2 Power”. What effect needs to happen for Anya to get the +2 Power?


The +2 Power is dependent on “becoming grounded”, she can get this bonus regardless of whether she pushed or not. You cannot “become grounded” if you are already grounded.


Does Anya’s with Tailwind’s “Hit, you moved” activate if the Anya was moved by the opponent (but did not advance or retreat herself)?


Yes.
Aria
If an opponent leaves a space with multiple Droids due to Laser Lattice’s Hit effect, does Aria get +2 Power per Droid?


No. Laser Lattice provides +2 power per space left that contains one or more Droid.
Arec
* Perceptional’s Start trigger should also have the text Arec’s Unique abilities’ Limited Ante trigger has, detailing that the Influence affects “Styles and Bases for both you and the Opponent.”


If a Token is used during the timing that it prevents (such as Fear being used with Perceptional’s Start trigger) does it prevent all triggers in that timing that have not yet activated?


Yes.


If a style/base creates a trigger that will happen on the following beat, can that trigger be prevented with Arec’s tokens on the following beat?


No. Only the creation of the trigger is considered part of the style/base (this can be prevented), but once a Trigger is created, it is not considered to be part of that style/base.


If a player does not have a Style or Base as part of their attack, will Determination’s Stun Immunity be applied to them?


No.
Baenvier
* Spellbreak should have a Stun Immune symbol in it’s guard box (rather than “0”)
* When styles are removed from an attack pair by Spellbreaker tokens or Spellforge, the base that remains is still considered an “attack pair”
* Curses’ After trigger gives the opponent +4 Power in addition to their existing Power
* Felfire should be marked as Baenvier’s β Finisher (rather than α)


When an opponent is hit by Spellbreaker, does Armour and Guard provided by their style(that is being removed) apply when Baenvier is dealing damage and checking if the opponent is stunned.


No. Spellbreaker removes the style during Baenvier’s hit trigger, and damage is calculated after hit triggers.


If Baenvier removes an opponent’s style that has had an effect trigger, but has not yet been applied(this can happen when Spellbreaker interacts with in time triggers), does the effect apply when it is time for it to, even if the style is not in play anymore?


No.
Borneo
* Divider should have a Stun Immune symbol in it’s guard box (rather than “0”)
* Borneo’s Switch card should have “DEX” in bottom right hand corner, instead of “DEV” (Borneo is from Devastation Extended, not Devastation)
Burgundy
If an effect prevents the Push/Pull of Scrawled’s start trigger, does the pain that was being Pushed/Pulled still get withdrawn?


Yes.


Burgandy’s unique ability before trigger states “calculate your attacks range from…”. Does this have any functional difference to “Check Range from…”?


No.
Burman
See “Larimore” (the fighter’s official name) 
Byron
There are currently no clarifications for this character.
Cadenza
* (Unleash) Cadenza’s unique ability card shows a new “Shield” token. It is intended that you use his old Iron Body token in place of Shield in his new kit. (both tokens have the same functional effect)
César
* (Dev Up) The upgrade kit did not come with a 5th Threat counter despite Cesar now having 5 in his kit rather than 4. Note that once he has 4 counters and gains another, he resets back down to 0 counters during recycle, so the 5th token is usually unnecessary.
* Suppression should state “the Opponent cannot Advance past you” on the reference to match the base. (instead of “cannot move past you”)
Cherri
* The Limited Ante on Cherri’s unique ability should state “Use Insight (Reveal: Cause a Clash. +2 Power if you could not).” to match the effect of the token.


Can Crimson clash attack pairs that are lower priority but have a tie breaker?


No, tie breakers prevent clashes.


If the opponent's attack does not include a base (such as a finisher), what does Stare’s Priority become?


If the opponent is missing a priority stat (such as an opponent that does not have a base), Cherri sees these as NA, which translates to 0, and Stare’s Priority becomes 0.2


Pre-ERR: If Crimson does not trigger a clash due to its Reveal effect (if the Opponent has higher Priority), does Cherri get +2 Power?


No, Cherri only gets +2 Power if the clash would have happened but was prevented (due to a tie breaker).


Does Mirage’s reveal trigger remove Tie Breaker (▴) from the opponent’s style?


Yes.
Cindra
* The Set-Up trigger on Cindra’s unique ability should have the following effect in addition to its current one: “Trash all Phoenix styles (Styles with red border).” 
* Human form’s Recycle trigger should have the following effect (instead of what it currently says): “Set your Life to 10. Exchange the positions of your current styles with the matching color Phoenix styles, wherever they are (Switch does not move). Become Phoenix.”
* Pre-Err Rising’s priority should be +1. (it is missing the “+”)
* TTS Cindra’s unique ability should not have its recycle ability.


How is the number of spaces an opponent has moved determined for Phoenix?


Each time a player leaves enters a space, they are considered to have moved one space. This means that advancing 2 is moving 2 spaces, regardless of whether the advance causes the fighter to skip over other fighter’s spaces. This also means that teleporting always only causes a single space of movement since you do not enter spaces in between the start and end location.
Cionaodh
* Stealth Takedown should have a priority tie-breaker icon on the reference card to match the finisher
* The Getaway should have a priority tie-breaker icon on the reference card to match the finisher


What does “those effects” refer to on Tricky’s hit trigger?


“Those effects” refers to Guard, Armor and Stun Immunity on the base the opponent discarded due to Tricky’s hit trigger.


Can Cionaodh’s UA Whenever ability happen multiple times when shifting Motorcycle marker multiple spaces with a single shift effect?


Yes. The Whenever ability interrupts other effects and resolves before the Motorcycle leave its next space, meaning if Cionaodh Advance/Retreats with his whenever effect, he will be in position to use the effect again if the Motorcycle continues shifting.
Claus and Wyndhal
* Tempest should say “Advance 1-3” on the reference to match the style. (instead of “Advance 1-4”)


How do close effects function with Claus and Wyndhal?


When Claus & Wyndhal close, close’s effect prevents further movement when they advance adjacent to the opponent before Claus & Wyndhal can prevent their movement with the passive effect of their unique ability (their unique ability cannot cause push or chip they close)


Blast instructs to “inflict 1 damage to the Opponent”. Is this different from inflicting Chip on the opponent?


Yes, inflicted damage is the same type of damage as hitting opponents with attacks. Unlike Chip, inflicted damage is compared against the opponent’s guard (when the damage a character is inflicted during the beat exceeds their guard that character is stunned), can be prevented by armor and can remove the opponent’s final life.


Is Claus and Wyndhal’s unique ability’s passive effect a movement replacement effect that applies in step two of movement resolution (see rules reference for full movement resolution)?


No. It is a movement interrupt effect (same timing as effects like Karin’s Coordinated).


Can Claus and Wyndhal use their unique ability’s passive effect while teleporting?


Yes. Teleports are just advances or retreats where only the final destination is entered. Resolve an advancing teleport with this ability exactly as you would normally, except only enter the final destination of your advance.
Clinhyde
* Vital Silver Infusion’s after trigger gives 3 Armor for the rest of the duel. It depletes and is removed at end of beat (like Armor typically does), but is reapplied at the start of each beat (in addition to being applied when the trigger initially resolves).
* The rules reference provides step by step guide to applying movement replacement effects, which may be useful to reference when applying Gravity’s passive effects


If Clinhyde chooses not to Pull/Push with Gravity, does he Advance/Retreat?

No. Gravity replaces all Advance/Retreat with the option to Pull/Push. If Clynhyde opts not to Pull/Push, no movement happens.


If Clinhyde uses Gravity to Pull the opponent past him with Dodge’s start effect, has he “moved past the opponent” and avoid attacks?


No. He has not moved past the opponent (the opponent was the one that moved).


Clive
System Shock’s start trigger has “no Modules in play” as a requirement. Do deactivated Modules count as in play, requiring Clive to have trashed all of his Modules to activate this trigger?


Yes, trashing Modules is the only way to remove them from play.
Dajiiin
* Wishful should have +2 Priority on the reference card to match the style. (instead of +3 Priority)
* Pre-Err Change My Past! should say “Pick up Styles and Bases from your discards” rather than “Pick up your discards” (other tokens/cards in discards cannot be picked up)


Wishful says “it [the Wish that was activated] is not Granted”. Does this mean that it can remove effects that the opponent had applied to them when the Wish was Granted?


No. This is just to clarify that “activating a Wish” does not cause its Granted effect to happen.


Does “your life cannot fall below 1” on Wish Granted prevent an entire instance of Damage that would make Dajiin fall below 1 life?


No. While Dajiin has this effect, only the damage that would reduce him below 1 life is prevented.


Who receives and makes decisions for Wishes’ Granted Effects?


These effects are only activated through Empowered’s [Opponent] Limited Ante, which grants the effects to Dajiin’s opponent. (meaning Dajiin never receives or is in control of these effects)
Dareios
* Unleashed/V4 Trials/Pre-Err “+2 Power” should not be part of Emeraldabier's reveal effect. This bonus is already applied by the stat box on the card. (Emeraldabier provides +2 Power each beat it is active, not +4 Power)
* Unleashed/V4 Trials/Pre-Err “+1 Power, +1 Range” should not be part of Zocean Zudd's reveal effect. This bonus is already applied by the stat boxes on the card. (Zocean Zudd provides +1 Power, +1 Range each beat it is active, not +2 Power, +2 Range)
* The recycle trigger on Dareios’ unique ability should say “Put active Drinks that are not in your Discard into Discard 1.” (instead of “Put any active Drinks into your Discard 1.”)1
* Emeraldabier’s Start trigger should state that the opponent chooses both whether and what direction of the Push/Pull. This Push/Pull is applied to Dareios, moving Dareios. Dareios is in control of deciding “the opponent” during this effect.2
* TTS: Keg’s passive effect should say “Drinks in Discard Piles do not move during recycle.” instead of “do not cycle”.
* Pre-Err Shuffling is missing a “+” in priority on its card and the reference card
* Pre-Err Slandering is missing a “+” before its Range value
* TTS-Print Mismatch: Print has Emberalbier’s and Zocean Zudd’s Range and Power modifiers as passive stats while the drinks are active, while TTS applies them in a reveal trigger
* TTS-Print Mismatch: Print has Aqueous Arbor’s effect making Dareios’ Power become N/A, while TTS makes Dareios’ Power become 0*.


Does the opponent or Dareios apply the Push/Pull on Emeraldbier?


The opponent is activating the push/pull which means Darious is the one that will be moved by the effect.


While Tea Transcendant is in discard piles, does it count as an “active drink” for Stumbling, Slandering and Slurred’s effects?


Yes. Even though it has no effects in the discard piles, it is still an “active drink.”


Do Dareios’ drinks in discard move with his discard attack pairs in addition to moving due to his Unique Ability’s recycle trigger?


No. Only attack pairs in discards move by default during recycle. The Unique Ability’s Recycle trigger is the only thing that moves drinks in discards. Note that this ability occurs even if attack pairs do not move during recycle (such as when a finisher is played).


Can Drinks enter the discard while Keg is in play?


Yes, they just can’t move if they already are in a discard.


Does the movement effect of Staggering combine into a single movement effect (advance 2 once rather than advance 1 twice for example) if the second part of Staggering performs it an additional time?


No. Every instance of “Advance or Retreat 1” is always a separate effect in this trigger.


How does Aqeous Arbor’s trigger interact with Vulnerable?


Opponent’s Guard still exists when they have Vulnerable (though it will be ignored when checking whether they are stunned. This means that Guard from a vulnerable character is still considered when looking at Aqeous’ Arbor’s hit trigger condition.
Demitras
There are currently no clarifications for this character.
Dolores
* The second option of the end trigger on Dolores’ unique ability should say “Trash 3 Force. If you do, regain your Wings.” (instead of “Spend 3 Force to regain your Wings”)1


Does “Wings Depleted” on Dolores’ UA refer to Wings being depleted during the current beat, or if Wings is in Dolores’ depletion?


This refers if Wings is in Dolores’ depletion.


Does an opponent that is teleporting move only one space for the purpose of Funerary Rite’s effect, or are they moving the distance between their start and end space?


Teleporting advances or retreats a character to a new space, without entering any other spaces, so they only move 1 space.


When choosing between Close and Retreat when using Wings, does Dolores need to select an option that is possible.
Yes, this is a single movement effect, Dolores cannot select an option that is not possible if the other option is.


Note however, that Close only applies its special properties during movement resolution. While selecting a Movement, the Close should simply be seen as a basic advance. This means that the Close can be selected while adjacent to the opponent (even if it will end up not causing movement), so long as there is space to advance past the opponent into (which will never be advanced into because Close’s effects will stop the advance while the Advance is being resolved).


Can Dolores use her Wings, while movement is not possible, effectively Anting Wings for only Priority?


Yes, but the movement is not mandatory if it is possible (Closing while adjacent to the opponent will not cause movement and is allowed to be selected though).


When Wings is depleted, is the choose one effect on Dolores’ unique ability card a choice between the force you normally gain during a beat and regaining wings, or in addition to the force she would normally gain?


This effect happens in addition to the force all fighters gain during recycle, meaning while Wings is depleted, Dolores can gain 1 additional force that she normally would each beat (or regain Wings and still gain force as normal).


Dravil
* Dravil receives the Ice/Steam bonus that matches the marker on the opposite side of him from an opponent (if Dravil is thought of as facing his opponent, he receives the bonus that matches the marker behind him)
* The passive effect on Dravil’s unique ability should say “Dravil’s Ice/Steam triggers activate if he is closer to the Ice/Steam Marker than any Opponent.” (rather than “the opponent”)1
* TTS Resonant should not have the “opponent on edge of the arena” condition on the reference card (so it matches the actual style)
* TTS Lunar’s Whenever trigger should say “Whenever you Advance past the opponent” instead of “Whenever your Form changes” on the reference card (to match the actual style)


While Lunar is part of Dravil’s attack, if he leaves a space, advancing past 2 opponents, how much Power and Armor does he receive?


Lunar’s Whenever trigger activate when Dravil advances past “the opponent”. There can only be one “the opponent” at a time, and the Whenever trigger only happens after an advance happens, so Dravil can only receive +1 Power and +1 Armor per space entered. However, note that if Dravil is advancing 2 (even as part of only one movement effect), and both spaces he enters during that advance causes him to advance past an opponent, Dravil will receive +1 Power and +1 Armor for both spaces he entered.
Eligor
* Eligor’s reminder card should state that Martial has +0~1 Range to match the style (instead of +0)
* Eligor’s Unique Ability’s ante trigger should have “for +2 Guard” as reminder text (Eligor receives +2 Guard from the token’s innate effect, and no additional from the Ante effect)
* Pre-23 Martial’s second trigger should say “5+ Vengeance Held” rather than just “5 Vengeance”


The rules say “your life cannot fall below 1” prevents any damage that was not taken, but Eligor’s Sweet Revenge card says that “You still take all damage dealt.” Which is correct?


When the rules and a card contradict, follow the rules on the card. This means Eligor will fully take all the damage (for effects that care about the amount of damage dealt, like stunning), but when losing life, he will never reduce it below 1.
Eliza
There are currently no clarifications for this character.
Endrbyt
* The reminder card for Seizing is missing in both Devastation Upgrade Kit and Remastered
* Enderbyt’s unique ability should say “You do not have Switch.” before at the start of its effect. (Enderbyt’s Switch replaces a normal Switch style)
   * All errata to Switch applies to the matching trigger on Enderbyt’s Switch
* Analysis Mode can only add styles to Endrbyt’s hand that were removed from the game during the current game (including those trashed during set-up)
* Dispersal’s text is refers to movement and movement effects (making its effect unclear). The effect functionally should be performed as follows: “If you would move, end your movement and regain 1 Energy instead.”1
* Note that Endrbyt has 3 reference cards rather than 2, detailing the additional styles, bases and finishers he adds to the game.
   * Endrbyt’s unique ability card should depict the 4 modes he adds to the game


Should Enderbyt’s opponent know which styles and bases he trashed(and by process of elimination which ones he selected) at the start of the game?


Yes. The position of all components is public information, and all set-up is revealed before discards are set.


Does Dispersal replace movement Endrbyt applies to himself as well as movement applied to him by the opponent?


Yes. The term “move” refers to Advances, Retreats, Pushes and Pulls.


Can Analysis mode’s Ante effect add a Switch that was removed from the game due to Endrbyt’s Switch’s own effect (when it plays finisher) to Endrbyt’s hand?


Yes.


Can Endrbyt’s Switch flip his Mode to a Finisher if he has no Finisher to flip to a mode?


Yes.


If an opponent activates a Push/Pull effect that offers “0” as a distance of the Push/Pull while Endrbyt has Dispersal played, does Endrbyt regain an Energy?


No. The effect only activates when Endrbyt is moved. The later parenthesis limits the Energy gain to 1 per movement effect, but the movement effect must cause a movement for this effect to apply.
Eustace
* Frostbite should have a Stun Immune symbol in its guard box (rather than “+0”)
* Elementary’s Reveal trigger’s condition should say “Frostflow Used” rather than “Frostflow anted”
* Frigid’s Reveal trigger’s condition should say “Frostflow not Used” rather than “Frostflow not anted”
* Rime Blitzer should be marked as Eustace’s β Finisher (rather than α)
Evil Hikaru
* The Evil Water token on the UA should have the text “-2 Guard” to match its effect on the actual token (instead of “Start: Advance 1”)
* The Evil Earth token on the UA should have the text “Start: Advance 1” to match its effect on the actual token (instead of “-2 Guard”)
* The condition on Dark Raging’s end trigger on his reference card should be “you moved” to match the style (instead of “you Advanced or Retreated”)


Does Dark Raging’s reveal trigger provide a bonus to the opponent if the opponent’s attack does not contain a base? (their attack is a finisher for example)


No bonus is provided. If the opponent’s attack pair does not have a base, it is not possible for their base to have a different name than yours as they have no base.


If an attack deals no damage when it hits an opponent with negative guard (due to Evil Earth), is the opponent stunned?


No. Damage was not dealt, so the opponent is not stunned.


Can “This attack includes Range 4” effect of Devestator be considered your maximum range for Pure Evil’s end effect?


No. Pure Evil cares about maximum attack range. “This attack includes Range 4” is positional range, referencing a space 4 spaces away from Evil Hikiru, not an attack range. (for more information about different things that use the word “range” see the glossary)


Is the “This attack includes Range 4” effect on Devastator affected by range altering effects?


No. In this case, “Range 4” refers a space that is 4 Spaces away from Evil Hikaru, so this effect is not altered in any way by things that alter players Range (such as style’s printed range or Kaitlyn’s Wormholes) or effects that replace Range. Note that printed range on Devastator is still affected normally.2


Does Dark Raging’s End trigger activate if Evil Hikaru was moved by the opponent (pushed or pulled), or only when he moves himself?


If any movement (Advance, Retreat, Push, Pull, Teleport) were applied to Evil Hikaru during the beat Dark Raging is played, it’s end trigger will activate.


Is Pure Evil’s End Trigger referring to Printed Attack Range?


No, it refers to Attack Range with all modifiers applied. (this does mean the note about “Range X” is meaningless, as range X only appears in Printed Attack Ranges, and always will be modified)




Feylana
Meticulous’ Hit trigger allows Feylana to perform a trigger effect of a base in her Geas pile. The next sentence of the hit trigger states that she cannot advance past opponents. Does the “cannot advance past the opponent” affect her while she is performing a base’s trigger?


No. Effects are performed in the order they are written. When Feylana activates Meticulous’ Hit trigger, she first performs a triggered effect of one of the bases in her Geas, then she applies an effect to herself that prevents herself from advancing past the opponent (for the rest of the beat).


Feylana’s unique ability card mentions returning opponent’s cards. What effect allows her to have opponent’s cards?


There are no known ways for Feylana to have possession of her opponent’s cards.


When Meticolous performs the effect of a trigger, is it creating a new trigger where the timing is ignored?


No. This is just performing the effect of the trigger, inside of Meticulous’ hit trigger.


This means Start, Before and After effects can still be performed with Meticulous even if Arec’s Fear/Hesitation has been applied this beat.2
Gar
* Gar has only 1 copy of each of her 7 unique bases (despite them being listed on her reference card and depicted on her unique ability card) 


Does Gar’s unique ability’s Whenever trigger apply to all bases or only bases that are currently being played as part of an attack?


“Your base” and “theirs”(the opponent’s base) only refers to bases that are currently part of an attack.


Does Gar have a usual set of bases(Grasp, Drive, Strike, Shot, Burst and Dodge) in addition to her unique ones?


No. Gar only has 7 unique bases.
Gaspar
Rule clarifications related to Multiplayer Rules can be found at the top of the document.
* Clone shares Gaspar’s Duplicated status (they always are either both Duplicated or both not Duplicated)2
* Gaspar is considered to be part of Clone’s components and Clone can apply effects to Gaspar if Clone’s effects state an effect happens to Gaspar using Gaspar’s name (such as Bladestorm and Warp)2
* Gaspar’s unique ability card’s Ante should be a Limited Ante instead
* Gaspar’s unique ability’s Recycle trigger should have the additional effect of making Clone a marker instead of a fighter
* Gaspar’s unique ability card should mention that the clone is not considered a marker while it is a fighter
* Replicated should state “performs the Attack of Duplicated’s Attack Pair” instead of “performs the Duplicated Attack Pair”. (the clone does not perform the whole attack pair, just the Attack portion of it, those being Before, Check range, Hit, Damage and After)
* Gaspar’s reference card should say that the clone has +0^ Priority (rather than +1 Priority)
* Pre-Err Cascading should state “Before: Teleport the clone or shift the clone to…” rather than “Before: Teleport or shift the clone to…” (the teleport can not be used to move Gaspar)
* Warp should have a default discard 1 symbol on it.
 
After becoming a fighter, when does Clone stop being a fighter (and become a marker again)?


Like all effects that do not have a component to track them, this effect ends when the beat ends.


What are Gaspar’s stats while he has no base (after using Replicated After trigger)?


A character with no base has no stats. When an effect cares about a stat that does not exist or is NA, the stat can be considered 0.2


Can Bladestorm give the Clone +2 Power while Duplicated is not active? (this matters when playing Replicated Bladestorm)


No, the Clone must exist and be a fighter to receive the +2 power.


If Gaspar has not activated the After effect on Bladestorm, can Gaspar still activate it after Bladestorm is moved to the Clone due to Replicated?


No, if a character loses a card that was part of their attack pair, they lose access to the triggers on that card.


The clone has no life. Does this prevent damage triggers from happening when damage is attempted to be dealt to the clone?


Damage is still dealt to the clone, it just doesn’t have life to lose. This means that damage triggers can still activate and effects that care about the amount of damage done, consider the amount of damage dealt as normal.


This also applies to checking whether Chip was applied.


Does Blank Infinity’s hit trigger consider the damage Gaspar will be dealing with when checking if the opponent is stunned?


No. Hit triggers happen before damage is dealt.


When the clone copies Inception, does the clone gain all additional effects currently affecting Gaspar?


No. The clone only copies the printed attack.


If the Clone is hit by an effect that affects cards in hand(such as “Discard a Style”) or the discard, do these affect the Gaspar player?


No. Clone is an “allied Fighter”, not Gaspar himself. Clone does not have cards in hand or discard piles, so is not affected by these effects.


Cascading states “Teleport or Shift clone to any unoccupied space”. What is the difference between Teleporting and Shifting the clone?


Teleport is used for fighter movement while Shift is used for marker movement. This effect states both teleport and shift so it can move the clone whether the clone is currently a fighter or marker. This effect cannot be used to move Gaspar.


Do “next beat” effects affect the clone if duplicated is activated the beat after they are applied?


No. All effects affecting the clone disappear when duplicated deactivates.


If an effect cares about what happened to the Clone on a previous beat, is the current beats Clone considered the same as the one that existed on the previous beat (even though Clone ceased to be a fighter between beats)?


Yes. The Clone always exists as the same clone, it just swaps between being a marker or fighter.


Is the Duplicated card a Style? (allowing it to be affected by effects that reference a style)


No.


Does the Clone becoming a fighter count as it “entering a space”.


No, it is already in the space, it is simply changing whether it is a marker or fighter.


Blank Infinity’s Hit trigger states “Opponent” rather than “the Opponent”. Does this have any functional difference?


Yes. “The opponent” refers to a specific opponent (fully described in multiplayer rules). “Opponent” refers to any opponent.


What happens if Luc’s Stasis Charge prevents the recycle trigger on Gaspar’s UA from activating?


Clone will continue being a fighter in the recycle phase, meaning it will generate 2 additional force for Gaspar’s team. Since it did not play its attack pair, it will not move it to its discard. Clone being a fighter is not tracked by any components, so it will cease being a fighter when the beat ends.


On the next beat, Duplicated will be activated from the beginning of the beat, and it will have a base set to it. This causes both effects of Gaspar’s Limited Ante ability to have no effect.2


What happens when Gaspar/Clone plays a Base that mentions a unique component that is not Gaspar’s (after picking it up with Blank Infinity)?


Characters can only interact with their own components, so nearly all of these effects will fail. A possible helpful question to ask when resolving these types of effects: How would this work if you and your opponent were both playing the same character? If your effect wouldn’t be able to interact with their components in that situation, Gaspar can’t either.


Below are further clarifications of some of the more confusing examples.


What is Dread’s (Alumis unique base) range if Gaspar plays it (after picking it up with Blank Infinity)?


NA. Gaspar does not have a Shadow for this effect to resolve.2


What is Bloodweapon’s (Xenitia unique base) range if Gaspar plays it (after picking it up with Blank Infinity)?


0~0. Gaspar’s Draw is considered 0.2


What is Vent’s (Endrbyt unique base) range if Gaspar plays it (after picking it up with Blank Infinity)?


0.2


If Gaspar plays Verdict (Feylana unique base) does he pick up bases in the Geas Pile (after picking it up with Blank Infinity)?


No. The Geas Pile is considered to be owned by Feylana, and thus only she can interact with it.2


Does Gaspar have ∆ for triggers on Vision (Lymn unique base) (after picking it up with Blank Infinity)?


No. Lymn gives herself a ∆ with her unique ability’s When trigger. Gaspar does not.2
Gerard
Can Gerard exchange between “3 Gold” and single “Gold” tokens freely, or must the “3 Gold” tokens be gained and spent in groups of 3?


Gerard may freely exchange a “3 Gold” token for 3 single “Gold” tokens at any time(and vice versa).
Hayden
* Potential has a TTS-Print Mismatch
   * Print:
1 Range instead 1~2
Start trigger instead of its 2 before triggers: “If you have more Fury than Control (in Supply and Depletion), +2 Power. Otherwise, +0~2 Range.”
End trigger has “Regain all Fury and Control” before “spend any amount of Fury and/or Control”.


Can Hayden spend counters to pay for a movement that is not possible?


Spending counters and the effects gained from doing so are considered different effects, so yes, Hayden can spend the counters, then have the following effect fail.
Heketch
   * (Unleash) Heketch’s unique ability card shows a new “Shadowstep” token. It is intended that you use his old Dark Force token in place of Shadowstep in his new kit. (both tokens have the same functional effect)
Hepzibah
There are currently no clarifications for this character.
Hikaru
   * Trance’s reveal effect should state “return Elements used this beat to your supply.” rather than “return the anted Elements to your supply.”
   * Sweeping’s start trigger gives the opponent a +2 Power bonus


Trance instructs to return Elements that were used this beat to your supply but Hikaru’s unique ability’s Ante effect states that tokens used with its effect cannot be regained on the same beat. What happens to used Tokens when Hikaru plays Trance?


The tokens are returned to Hikaru’s supply and are available to be used again as if they were regained. Note the trance’s effect does not actually say to “regain” a token, so it gets around the “cannot be regained” effect.


Can the Element used during Geomantic’s Start trigger be regained on the same beat it was used?


Yes. Only Hikaru’s Ante effect states that the used Element cannot be regained during the current beat.
Himel
There are currently no clarifications for this character.
Iaxus
   * Iaxus’ Hit trigger on folding should be replaced with the following trigger: “Hit: Push 1-5 if you are at Range 1. Otherwise, Pull 1-2.
   * Plane Step should say “... within this Attack’s Range.” (rather than “...within Range.”)


If Folding’s Hit trigger activates while at Range 1, but fails to Push, does Iaxus Pull?


No. Iaxus only pulls if the Opponent is not at Range 1 before the first effect of the trigger.


Does “in this attack’s Range” on Plane Step include spaces behind you (in the opposite direction of the opponent), or only spaces in the direction of the opponent?


This counts spaces in your Range on both sides of you.
Irialandradayamorella
   * Galaxy Spear Atamos should be marked as Irialandradayamorella’s β Finisher (rather than α)


Can Iralandradayamorella have multiple Facades active?


No. Facades are forms, and becoming a form deactivates all other forms.


If Iralandradayamorella has not applied a Transform or Stabilize, will Galactic apply both?


Yes. Galactic causes both Transform and Stabilize to be applied irrespective of them already being applied (but will not reapply ones that have already been applied).
Jager
   * The unique ability Recycle trigger should say “if you executed a Signature Move” instead of “if you played a Signature Move”.
   * The unique ability’s Recycle trigger is clarifying that attack paris cycle when they normally would. It does not cycle them in addition to when they normally would.2
   * The second sentence of Sign of the Wolf’s effect should say “Execute a Signature Move from your hand instead of this finisher.” (instead of what it currently says)2
   * Jager’s Limited Ante says to ” execute its[a Signature Move] attack”, but this is meant to convey that he acts as though it is set; applying its Priority and passive effects in addition to using its stats and triggers during the Attack step (instead of using any of the stats or effects of what Jager otherwise had set).2
   * Hounding’s Hit trigger should say “Reveal Signature Move placed by Ante:...” instead of “Reveal, Signature Move anted:...”
   * Menacing should have a Stun Immune symbol in it’s guard box (rather than “+0”)
   * Sign of the Wolf should be marked as Jager’s β Finisher (rather than α)


Do Attack Pairs that were not revealed become revealed when they cycle into discards.


Nothing states to do this. Remember though, you can always request to know the position of any component except for during the set phase. So players should know what cards are in Jager’s discard, even if they are not revealed. (for ease of use, it is recommended to just reveal them) 


(Pre-Err) Sign of the Wolf states “any Signature Move”. Does this allow Jager to recover multiple signature moves?


No. This effect allows Jager to recover 1 signature move of the player’s choice.
Jin
   * The Set-up trigger on Jin’s unique ability card places a Scouter on each edge of the Arena


Dimensional states “Advance 4.” on the style, but “Advance exactly 4.” on the reference. Which one is correct?


There is no difference between “advance 4” and “advance exactly 4”. (both are correct)
Joal
   * Dual Wield’s Before trigger should say “Swap your attack’s base…” (rather than “Swap your base…”)
Can Joal become stunned due to Dual Wield changing the amount of guard he has?


Fighters only check whether they are stunned when they are inflicted with damage (a fighter is stunned if the total damage they have been inflicted during the current beat is greater then their stun guard). Joal lowering his guard will never stun him within itself, but it may make the difference between him being stunned or not if he is inflicted with damage later in the beat.


If Joal has Armor when being hit while using Relentless, does the armor apply before or after Relentless checks to see the amount of damage Joal is taking?


After. Relentless states “if you would”, and Armor prevents damage from being dealt.


Runeblade’s After trigger states “Opponent” rather than “the Opponent”. Does this have any functional difference?


Yes. “The opponent” refers to a specific opponent (fully described in multiplayer rules). “Opponent” refers to any opponent.


Do stats being set to a specific value (such as due to Lymn’s Maddening) persist when Joal swaps how base with Dual Wield?


No. Your stas don’t exist when you remove your base (until you set another base) and since you do not have stats, them being set to a specific value is lost. Note that all other bonus and penalties to priority that have been applied to Joal still exist, and will apply again when a new base is set.2
John
   * John’s Unique Ability’s Ante should say “Spend a Stoneskin…” (instead of “Use a Stoneskin…”) (The Ante effect already applies its effect, so its innate effect should not be applied in addition)
   * Flesh to Stone’s Hit effect changes the Armor applied from 2 to 3 when using Stoneskin on yourself.
   * Flesh to Stone’s After effect changes the Armor applied from 2 to 0 when using Stoneskin on an opponent.


Can movement that will fail count as a fighter’s first move during a beat for the purpose of Stoneskin’s effect?


No. It specifies the first time a fighter would move, so the fighter has to be activating a movement effect that would move them.


Does Flesh to Stone’s Hit or After effects immediately change the amount of Armor gained to John or his opponent if John used Stoneskin earlier in the beat he played Flesh to Stone?


No. Flesh to Stone does not change the amount of Armor gained from previously used Stoneskins, it changes all future uses of Stoneskin.


Solid gives a bonus based on whether John is active or reactive player during reveal. How does this work considering the active player is determined at the end of the reveal step?


There is always a player that is active player. Active player is redetermined at the end of the reveal step, but before that point each beat, the active player remains the same as the previous beat (whoever is holding the active player card is still active player). Note that at the start of a duel, active player is given to a random player, and this will determine the bonus for John if Solid is played on the first beat of the game.


When John applies applies Stoneskin’s effect on the opponent, is it considered one of his triggers or theirs? (this can matter for effects like Luc’s Stasis Charge passive)


It is considered a trigger the opponent has (not John).


At what point in the movement resolution process (described in the rules reference) does Stoneskin’s When trigger occur?


During step 4, after a movement is selected, but before it is executed.2
If the opponent has already moved this beat and John applies Stoneskin to them, will it prevent their next movement?


No. Stoneskin’s When trigger only can activate if it is the opponents first movement during the beat.
Juto
   * Spellbolt should have +0 Guard on the reference card to match the style (rather than +3 Guard)
   * Juto’s Switch card should have “DEX” in bottom right hand corner, instead of “DEV” (Juto is from Devastation Extended, not Devastation)


Kai
   * The Perplexed portion of Kai’s UA should say “The moment you become Perplexed, gain -1 Priority to yourself for each active Function, then deactivate all Functions. You may not use your unique ability’s Ante.” (instead of what it currently says)
   * When Kai’s opponent correctly guesses a function’s name during his unique ability’s Ante effect, the Kai player should still reveal the inactive function to prove that the opponent guessed correctly2


Are the boxes that Kai has open information for the opponent?


Deactivated cards are kept face down, so the opponent does not know which Function Kai selects when he uses his ante. It is intended that the opponent should know what the name of each box is, and what their effect is. The opponent should be allowed to look at Kai’s boxes at any other time other than ante to remind themselves as to what his boxes are and making a reference for the boxes names and effects is acceptable.


Does Kai receive a Priority penalty for a Box that the opponent guessed correctly? (in addition to his active boxes)


No. Kai only receives penalties from boxes that were active, and a box is only activated after if the opponent guesses the box incorrectly. 


Is the printed -1 Priority on Strange a “Priority penalty”?


No. Only stats that are provided though effects are considered penalties/bonuses.


Can Kai’s priority be modified after it has been set 4 by Master Key’s effect?


Yes. Master Key’s reveal trigger sets Kai’s priority to 4 when it activates, effectively ignoring the effects of all previously applied Priority modifiers(including his style’s priority modifier) to him, but his priority can still be modified above or below 4 with effects that are applied after Master Key’s effect.


Does the “your Priority becomes 4” effect of Master Key persist if Master Key is clashed?


No. Your priority doesn’t exist when Master Key is clashed (until you set another base) and since you do not have a priority, it being set to 4 is lost. Note that all other bonus and penalties to priority that have been applied to Kai still exist, and will apply again when a new base is set.


Do penalties(and bonuses) to priority still exist after Master Key sets Kai’s priority to 4, allowing Strange to raise priority further?


Yes. These penalties/bonuses are still being applied to Kai, just do not have any current effect on his priority since his priority has been set to 4.


Does Kai’s opponent have to guess the name of a function when Kai uses his Unique Ability’s ante effect? (can his opponent choose to guess something that is known to be wrong?)


There are no restrictions on what the opponent can guess. They can guess something that does not match the name of any of his boxes.


Is Perplexed a trigger?


No. Despite formatted like one it is only written like this to define it.


What happens if Kai uses his unique abilities Ante when he has all his functions active?


The Ante is incapable of doing anything when Kai has 5 active functions, thus cannot be used.2
Kaitlyn
   * The rules reference provides step by step guide to applying movement replacement effects, which may be useful to reference when applying Paradox’s passive effects 
   * Paradox will not replace a single movement effect twice (if its first passive effect replaces an Advance movement effect with a Retreat, its second effect that replaces Retreats will not affect this individual movement effect)


Does “in this attack’s Range” on Kaitlyn’s unique ability card include spaces behind you (in the opposite direction of the opponent), or only spaces in the direction of the opponent?


This counts spaces in your Range on both sides of you.


If Kaitlyn’s Range is NA, is it considered 0, allowing Kaitlyn to place Wormholes on her own space with her unique ability?


No. NA range is not 0 range (it is no range at all), so the effect fails.


The rulebook mentioning that NA range can be considered 0 when it needs to be checked as a numerical value does not apply here as it’s value is not being checked(this effect checks where the range is, not what its value is). This rule only comes up when the value of range(or power) is being compared to another value. (such as “your maximum range greater than the opponent’s”)


When Kaitlyn uses Telepresents’ Before effect to calculate a range from a space other than her position, does this also affect her “attack’s Range” for her After effect on her unique ability card?


Yes. Unless otherwise stated, effects applied to a character last until the end of the beat.


Can Kaitlyn ignore the -1 Range applied by her Wormholes at times other than when she “check Range” for an attack? (such as when determining her attack’s Range for her After effect on her unique ability card?)


No. The passive effect on her UA specifically allows Kaitlyn to ignore the -1 Range during the “check Range” step of an attack. The -1 Range will always be applied to her attack Range at other times.


Does Kaitlyn’s unique ability (that affect’s range) affect opponent’s when they are using triggers that have range requirements in their requirements?


No. Bonuses and penalties to range affect Attack Range(the number used to see if you hit during activation), it does not affect the range you are at in comparison to the opponent(which is what triggers that have range requirements are checking).


Is Kaitlyn allowed to select an effect with Illimitable’s Choose One that includes a movement that would fail (to get the stats associated with that movement)?


Yes. Within a single movement effect (ie “Advance 1-2”), you must choose a movement that will not fail, if possible. “Choose One” effects are not movement effects(though sometimes contain movements inside of them), so you make the choice for these effects before determining whether your choice will fail or not.


Transposition’s bonus power is based on “Wormhole withdrawn”(“withdrawn Wormholes” in TTS). Is this referring to Wormholes in your supply?


No. “Withdrawn” here refers to the act of withdrawing a Wormhole, so the power bonus is equal to the number of Wormholes that were withdrawn during the current beat either due to Telepresent’s before trigger or Kaitlyn’s Unique Ability’s Whenever trigger.


What happens if Kaitlyn activate’s Telepresent’s Before effect while there are no Wormholes on the board?
Kaitlyn will have nothing to check range from, so her attack will not hit.
Kajia
   * The Multiplayer Rules provides an explanation as to who “the opponent” is when fighters are advancing past others, which may be useful to reference to resolve Kajia’s unique ability’s whenever trigger
   * Pre-Err Kajia’s unique ability should clarify that insects in her discards are considered in her depletion as well


Does “Depleted Insects” on Parasitic refer to insects that were depleted this beat, or insects that are in Kajia’s depletion?


This refers to insects in Kajia’s depletion.


Do Kajia’s Insects in discard move with her discard attack pairs in addition to moving due to her Unique Ability’s recycle trigger?


No. Only attack pairs in discards move by default during recycle. The Unique Ability’s Recycle trigger is the only thing that moves Insects in discards. Note that this ability occurs even if attack pairs do not move during recycle (such as when a finisher is played).


Why does the Devastation Upgrade include 2 additional insect counters when the amount her kit needs has not changed?


There was a misprint in an earlier print of Devastation which was missing 2 Insect counters. These 2 additional Insect counters are for people who have that version of Devastation (they are not needed if you had a copy of Devastation that included the correct amount).
Kallistar
There are currently no clarifications for this character.
Karin
   * Pre-Err Coordinated passive ability should be replaced with the following trigger; “When the Opponent enters Jager’s space, Chip 2, Armor 1, and stop the Opponent’s movement.


When activating Full Moon’s Start trigger, if Karin teleports but does not teleport to Jager (due to replacement effects such as Containment), does she place Jager in the space she left?


No. Placing Jager in the space left is contingent on teleporting to Jager’s space.
Kei
   * Crystal’s when trigger should say “When you are hit, place a Gel in your space, then Retreat 1-2. If you placed Gel and Retreated, +2 Power.” (instead of what it currently says)
   * Reconstitution’s End trigger should say “... space within attack Range” (instead of “space within Range”)
   * TTS-Print MM In print Kei has an effect on his unique ability that says “Placed Gel must come from Kei’s supply.” This is missing in TTS.


Does gel between the opponent and Kei always provide Kei with +0~1 range or just during the beat when it is placed?


This bonus is only applied the beat that the Gel is placed.


Reconstitution's text does not mention to ignore Kei's Ante ability. Does Kei Ante affect the range of Reconstitution?


No. An asterisk on a range indicates that it is a set range and it's range cannot be modified by any effect.


Does “in this attack’s Range” on Reconstitution include spaces behind you (in the opposite direction of the opponent), or only spaces in the direction of the opponent?


This counts spaces in your Range on both sides of you.


Does the after trigger on Divergent need to be able to retreat to place a Gel?


No. The Retreat is conditional on placing a Gel, but Gel can be placed even if the retreat would fail.


Is Gel a trigger?


No. Despite formatted like one it is only written like this to define it.
Kehrolyn
Can Kehrolyn have multiple Morphs active?


No. Morphs are forms, and becoming a form deactivates all other forms.


What happens to the style that is revealed by Strain?


It remains in the player’s hand (and can be affected by things that affect cards in hand). When the current beat ends, it loses its revealed status (so the opponent does not know whether it is being set or not on future beats).


Does Mutated apply the stats and effects of a style revealed by Strain again?


No. Strain applies its effect during reveal (it is not passively active for the entire beat).


Will Kehrolyn change her form during the beat she activates a finisher.


Yes. Since she does not have a style with a Morph, she will become Stable.


How does Mutating and Mutated apply triggers again?


They provide an additional copy of the trigger. This allows other triggers with the same timing may be ordered between the original and copied trigger (Grasp in between two instances of Whip’s trigger).


If Mutating is played while Mutated is active (is possible with Dajiin’s Change My Past), is an infinite loop created?


Yes.


Technically these reveal triggers will continue infinitely and the game cannot proceed. Players and tournament organizers should be aware of this interaction and prepare a resolution if this interaction could occur during a game. A fan suggested resolution is present below:


Kehrolyn reduces her life to 1 (representing suffering Chip 1 infinitely), then the game immediately ends and the winner is determined using the same method as when a game ends due to the Force Pool running out.
Khadath
Does “in this attack’s Range” on Blight include spaces behind you (in the opposite direction of the opponent), or only spaces in the direction of the opponent?


This counts spaces in your Range on both sides of you.


If Khadath’s Range is N/A, is it considered 0, allowing Khadath to place Gate on his own space with Blight?


No. N/A range is not 0 range (it is no range at all), so the effect fails.


The rulebook mentioning that N/A range can be considered 0 when it needs to be checked as a numerical value does not apply here as it’s value is not being checked(this effect checks where the range is, not what its value is). This rule only comes up when the value of range (or power) is being compared to another value. (such as “your maximum range greater than the opponent’s”)
Kimbhe 
   * Pre-23 Caster should have a Stun Immune symbol in its stun guard box (rather than “SI”)
   * Kihmbe’s unique ability has a TTS-Print Mismatch
   * Print:
There is a passive effect that states “Any fighter on the Staff has +2 Power” instead of a Whenever trigger.
Kora
      * Sandstorm should have +3 Guard on the reference card to match the style (rather than -3 Guard)
Larrimore
      * Dragon Descent should be marked as Larrimore’s β Finisher (rather than α)
Lesandra
      * The Blood section of Lesandra’s unique ability should convey the following (instead of what it currently says): “Each point of damage you deal provides +1 Blood. (Blood resets to 0 after the Recycle step)”2
      * The condition on Pactbreaker’s start trigger should be “did not use a Familar’s Ante” (instead of “did not Ante a Familiar”)
      * Pre-Err Mazzaroth’s Start trigger should say “Trash all active Familiars” (Not “all Familiars”)


Pactbreaker Start effect states to spend 3 Life to gain 3 blood. Can’t Lesandra do this at end of beat anyways, using her unique ability?


Yes, the important distinction here is that when Lesandra activates this trigger (she will if she plays the style without using the ante effect of a familair), she must spend 3 life to gain 3 blood, it is not optional like the effect of her UA.
Lixis
      * (Unleash) The upgrade kit is missing the reminder card for Venomous’ next beat effect


Luc
      * Luc’s Unique Ability’s Reveal and Start trigger should refer to “Time spent during ante” rather than “Time anted”
      * (Unleash) Luc’s unique ability card shows new pentagon time counters. It is intended that you use his old circular time tokens in place of these counters in his new kit.


Does spending 2 Time have any different effect than spending 1, and does spending 4 Time have any different effect than spending 3?


No. There really is no reason for Luc to choose to spend 2 or 4 Time, as he can get the exact same effect associated with that amount of Time for 1 less Time.


Are passive abilities (written entirely in bold without an associated trigger timing) considered “triggers” for Stasis charge?


No.
Lucida
      * Insatiable’s When trigger should say “When you are hit by an attack at Range 1…” (it cares about position of the source of the attack, not necessarily the Opponent)
      * TTS-Print Mismatch Lucida’s UA has a 
      * Print:
The Limited Ante states “Use up to 2 Consume Tokens…” (instead of “Use a Consume…)
Lucius
         * Lucius’s unique ability’s end trigger should say “Activate a Shackle that was not deactivated during your ante this beat.” (rather than “was anted this beat”) 
Lymn


Does Lymn’s receive effects from each trigger that disparity is equal to or greater than, or only the bonus from the highest disparity effect met?


Lymn receives effects of every trigger that has it’s disparity met or exceeded. (the effects stack)


Does Maddening’s start effect alter Power or Δ?


Power (Power will be set to the value of Δ).


Can power be modified after it becomes Δ due to Maddening’s Start effect?


Yes. Maddening’s Start trigger sets power to Δ when it activates, effectively ignoring the effects of all previously applied power modifiers(including styles’ power modifier), but power can still be modified above or below Δ with effects that are applied after Maddening’s effect.
Magdelina
         * TTS-Print MM In print, Level 2 has +2 Guard and in TTS it has +1 Guard
         * (Unleash) Magdelina’s unique ability card shows Trance counters with new art. It is intended that you use her old counters in place of these.


Does Safety prevent all damage if the damage Magdelina would take exceeds X+3?


Damage is always done as much as possible. So damage is dealt to Magdelina, but is capped at X+3.


How does Safety interact with other effects that prevent damage (such as Armor)?


Safety provides the maximum damage that Magdelina can receive from a given instance. All damage will be dealt normally until that maximum is reached, then the rest of the damage is prevented. This means that if Magdalena has another effect reducing the damage she would be dealt, it applies normally, as she is taking damage before she reaches Safety’s damage maximum.
Malandrax
         * Malandrax’s unique ability should state "When the Opponent fulfills the Trigger condition on a set Trap Card, you may reveal it and perform its Spring effect. If you do, pick it up." (instead of “If  the Opponent fulfills the Trigger condition on a set Trap Card, reveal it…”)
         * Malandrax’s unique ability’s end trigger should say “pick up all traps” rather than “pick up any traps”.
         * Pre-23 Precision’s Whenever trigger should say “Whenever the Opponent ends an Advance or Retreat effect (they moved 1 or more spaces)...” instead of “Whenever the Opponent Advances or Retreats…” 


When Malandrax moves adjacent to an opponent, does this fulfill Alarm Trap’s “The Opponent enters a space adjacent to you.” trigger?


No. (the opponent is not entering a space)


How does close interact with Alarm Trap?


When Malandrax’s opponent enters a space adjacent to him, Malandrax may activate Alarm Trap. If he does, he retreats, but the Close effect has not yet tried to advance past him, so the close will continue its full distance (or until it would cause Malandrax’s opponent to advance past him).


Does inflicted damage from Smasher trap activate the damage trigger on Calculated?


No, Damage triggers only activate off of attack damage. (damage based on a character’s power)


If Malandrax pushes or pulls the opponent, have they “moved” for the purpose of Smasher Trap?


Yes. Advance, Retreat, Push, Pull, Teleport are all considered.


If an opponent moves, then moves again to return to the position they started the beat at, have they “moved” for the purpose of Smasher Trap?


Yes.


When an opponent has a movement effect that has multiple options (such as advance 1-2 in this example), can they advance 1, see if Malandrax activates a trap, then decide to advance a greater distance or not based on whether Malandrax activates a trap?


No. Players must declare what movement option they will be selecting before they start moving.


If during an opponent’s advance, Malandrax’s movement from Alarm Trap causes Malandrax to switch sides with the opponent, does the remainder of the advance continue in its original direction, or change directions and move towards Malandrax? (this can happen against Paradox)


The advance will continue in its original direction. The direction of a Movement cannot change mid movement.


If Malandrax’s movement from Alarm Trap causes the remainder of an opponent’s movement to move them past the edge of the arena, what happens? (this can happen against Paradox)


The opponent’s movement stops after Malandrax’s movement.


If the opponent is stunned, will Smasher trap activate (if they have not moved) at the timing when the opponent would have attacked?


No. The opponent must conclude an attack without moving for Smasher Trap to activate. It cannot activate if no Attack occurs.


Smasher Trap instructs to “inflict 2 damage”. Is this different from inflicting Chip on the opponent?


Yes, inflicted damage is the same type of damage as hitting opponents with attacks. Unlike Chip, inflicted damage is compared against the opponent’s guard (when the damage a character is inflicted during the beat exceeds their guard that character is stunned), can be prevented by armor and can remove the opponent’s final life.


What is the timing of “ends an Advance or Retreat effect”?


A movement effect ends the moment a fighter enters the final space of their movement.


This is the same timing that Alarm Trap can trigger, so Malandrax can select the order of Alarm Trap and Precision’s When triggers.


Are “Trigger:” or “Spring:” effects on Malandrax’s effects triggers?


No. Despite formatted like ones they are only written like this to define it.


If Malandrax has opts not to perform a Trap’s Spring effect when his unique ability’s When trigger activates, can he perform the trigger again later in the beat if the condition for the When trigger is met again?


No, when triggers only activate once per beat. It is expended regardless of whether Malandrax performs the Spring effect or not.


Note, it is known that this creates a non-enforceable game state. This can be avoided by using custom components described here: temporary description of components


Does Malandrax have to reveal his UA’s When trigger would activate against Luc playing Stasis charge (even though it is non-enforceable)?


Yes.2
Marmelee
There are currently no clarifications for this character.
Merjoram
         * Merjoram’s Unique Ability’s end trigger should say “Return any Tactics set this beat to your hand.” instead of what it currently says.2
         * Warrior’s first before trigger should state that the opponent chooses both whether and how far to retreat (Merjoram is not in control of whether the retreat happens). Marjoram is in control of deciding “the opponent” during this effect.2


Are power bonuses applied to the opponent assessed when resolving Merjoram’s Tactics?


No, only the printed power of both players is considered.


If a clash occurs while Merjoram has a Tactic set, do the stats gained(or not gained) reset and get checked again after each subsequent reveal of attack pairs?


No. Triggers can only happen once per beat. In this case the trigger will activate while the initial bases are in play and any bonuses(or lack of bonuses) will be retained for the duration of the beat, even if a clash occurs.


Does Merjorm’s Unique Ability’s Limited Ante effect apply the Reveal trigger effects of her revealed Tactic in addition to the trigger applying the effect itself?


No. The effect of the Tactic is to gain that reveal trigger. Triggers only can resolve once. (“reveal and perform its effects” are redundant to state on the Ante effect)
Mikhail
         * Mikhail’s unique ability’s Reveal trigger’s condition should be “no Seal Used” rather than “no Seal anted”
Oriana
         * Meteor should have 4 power on her reference card to match the base


Can Oriana exchange between “3 Magic” and single “Magic” tokens freely, or must the “3 Magic” tokens be gained and spent in groups of 3?


Oriana may freely exchange a “3 Magic” token for 3 single “Magic” tokens at any time (and vice versa). 


When does Oriana start resolving the effects of Unstable?


The opponent will first select all effects that Oriana will perform, then Oriana resolves the effects.2
Oriax
         * The second sentence of Strike Down’s Reveal trigger’s effect negates effects that have already been applied by Deity’s this beat. (non-persistent effects like discarding cards are not reversed)
Ottavia
         * (TTS) Ottavia’s Ante trigger on her unique ability should say “If the Opponent’s next ante is a pass, the Ante phase/step ends.” after its initial effect instead of “then pass”.


The text in italicized text in brackets at the bottom of Ottavia’s unique ability card says that “Ottavia can attempt to lock onto each priority revealed” in a clash. Does she get to use her Ante ability every clash?


No. This text’s intent is to remind players, that they compare the opponent’s priority to their Target Lock during every reveal(there will be multiple reveal steps in a beat if there are clashes), though the number set as their target lock does not change(Ottavia can only set her target lock with her Ante, and the ante phase happens before any reveals).


Is Lock-On a trigger?


No. Despite formatted like one it is only written like this to define it.


When does Ottavia determine who the Opponent is when assessing whether she has the “Locked On” state?


Each time “Locked On” appears in a trigger condition, Ottavia re-assesses whether she has Target Lock (and can choose which Opponent she is comparing her Target Lock to in multiplayer).2
Pendros
         * Pre-23 The Lightning Storm marker and its image on Pendros’ unique ability card should both say “Suffer Chip 3” 
         * TTS-Print MM In print, Pendros’ unique ability’s Before trigger specifies that Environments must be placed face-down. (this is not specified in TTS)


Does the “avoid the attack” effect of Tectonic happen when Pendros, or the opponent is on the face up Environment?


When playing Tectonic, Pendros avoids opponents’ attacks if his opponent is on a face-up Environment.


Are face down environments considered to have different names, allowing multiple to be placed in the same space?


Yes. Note that Pendros’s unique ability cards Before trigger can only place environments on a space without another Environment. The only way to place an Environment on a space that already contains an Environment is with Wandering’s Damage trigger.
Raritti
         * The Raritti Solo Fighter does not come with reminder cards for Fate Cards’ “next beat” effects


When cards are dealt into the Spread, does the card that remained in the Spread need to be in the same position in the new Spread as it was in the previous Spread? (for example, if the card that remained was on the left end of the Spread does it need to be on the left end in the new Spread?)


No. When dealing cards into the Spread, the dealt cards may be positioned however Raritti chooses relative to the card that remained in the Spread.


Do Fate’s that care about the number of adjacent Fates check how many are adjacent when they activate their effect, or on the next beat when the effect is applied?


These are not passive effects; they apply their effect based on the number of adjacent active Fates when they are activated.
Rheye
         * For Chains, an opponent is considered to have “stop moving” when they complete the movement effect which caused Chains’ effect to be performed
         * On Rheye’s Reference card, her Might talisman is mislabeled as “Silence”


Does Rheye’s Silence prevent the remainder of the opponent’s trigger that caused Silence to activate?


No. It prevents further triggers.


Can Rheye place talismans in spaces occupied by herself or the opponent?


Yes. Note that the opponent must move onto the Talisman for it to activate, so if it is placed on the space containing an opponent, it will not activate until the opponent moves off and back onto that space (it can still be activated normally by Sacrificial).


Does Divine prevent two separate Talismans with the same effect from performing their effect during the same beat?


No. It just prevents an individual Talismans from performing its effect multiple times.2


Are passive abilities (written entirely in bold without an associated trigger timing) considered “triggered effects” for Silence?


No.


If Rheye is able to select a direction in which she cannot move with Angelic’s End trigger?


No. A movement that is possible must be selected if one exists.
Rexan
         * The -1 Power and -1 Priority effect of Curse is applied to the fighter who uses the Curse
         * Rexan’s reference card should say “Curses grant the opponent -1 Power and -1 Priority when used.” to match his unique ability card (instead of "Curses grant Rexan +1 Priority and Armor 1 when anted.")
         * (TTS) Rexan’s Unique ability’s Ante effect should just say “Use a Curse.”
         * (TTS) Curse’s effect should be “-1 Power and -1 Priority” (instead of +1 Armor and +1 Priority)
         * TTS-Print MM In print, Rexan has various effects that gives the opponent negative Power. In TTS they are all formatted as providing Rexan with Armor. The passive Armor 1 on Enervating is the only instance where it is formatted as Armor in both versions. 
         * TTS-Print MM In print, Malediction has the trigger “Whenever you would take more than 3 damage, if you hit the Opponent this beat, take 3 damage instead.” and its hit trigger’s only effect is “Regain a Curse.” In TTS, Malediction does not have the Whenever trigger, and the hit trigger’s effect is “Regain a Curse. This beat, whenever you would take more than 3 damage, take 3 damage instead.”


Does Rexan Chipping 2 when he fails to Regain a Curse apply whenever he fails to Regain a Curse or only when he fails to Regain a Curse during his “When I am hit…” trigger?


Chipping 2 is only part of his “When I am hit…” trigger. 


Zero Hour instructs to “inflict damage”. Is this different from inflicting Chip on the opponent?


Yes, inflicted damage is the same type of damage as hitting opponents with attacks. Unlike Chip, inflicted damage is compared against the opponent’s guard (when the damage a character is inflicted during the beat exceeds their guard that character is stunned), can be prevented by armor and can remove the opponent’s final life.
Rin
         * Rin’s cards should have “WAN” in bottom right hand corner, instead of “DEV” (Rin is from Wanderers, not Devastation)
         * Ninja Mist should have +0~1 range on the reference to match the style (rather than +0 range)
         * Deep Freeze should have priority tiebreaker on the reference to match the style


Is there a difference between “Frost in your supply” and “Frost Held” (Frost Art: uses both)?


No.
Rukyuk
         * Rukyuk’s unique ability’s Before trigger condition should be “Ammo not Used” rather than “Ammo not anted”


Does spending an Ammo with Gunner’s before effect count as using an Ammo for the Before effect on Rukyuk’s unique ability?


No. Using and spending are not the same thing.
Runika
If an Artifact that has had its Overcharge trigger performed during the current beat is deactivated, does Runika lose the effects of the Overcharge trigger?


No. It is a trigger, so its effects are applied when it is performed, and those effects last until the end of the beat (the effect is not tied to the Artifact being active, all that matters is if the trigger was performed or not).


Can deactivating Shield Prism during hit effects make the difference between stunning and not stunning Runika?


Yes. A fighter becomes stunned when they are inflicted with damage and the total damage they have taken this beat exceeds their guard. Shield Prism’s guard is passive, so the moment Runika deactivates shield prism, she has 3 less guard. Notably, Runika’s “When you are hit” (which can deactivate Shield Prism) will occur before damage is inflicted from an attack that activates this trigger.


Note that a fighter only checks whether they are stunned each time they take damage, so if Runika’s guard falls below the amount of damage she has already taken during the current beat, she is not stunned unless she is inflicted with damage again.


If an inactive Artifact is trashed, does the trashed Artifact count for Maintenance's Start trigger?


No. Trash removes the component from the game, so it is no longer considered.
Sagas
Is Tie Breaker (▴) considered a priority bonus that Sagas can gain with Mirror?


Yes.


Does Negation’s Guard removal effect remove Stun Immunity?


No. Stun Immunity is not an amount of Guard, it is a passive effect. 
Sarafina
         * Fulminating Vortex should be marked as Sarafina’s β Finisher (rather than α)


Is Sarafina allowed to have 11 or more force during a beat due to Field’s Effect?


Whenever a player gains force, putting them at 11 or higher force, they must immediately trash force until they have 10 force.
Seth
         * The first Whenever trigger on Mimic should function as “... Retreat the 0-X, where X is the same distance first, as far as possible.” (Seth will retreat as far as possible if the full distance is not possible)2


Does Seth get the effects of his unique ability’s Reveal trigger if the opponent sets the named base after a clash occurs (but was not the initially set base)?


Yes. Reveal triggers are checked to see whether they activate during every reveal step, until the Reveal trigger has been activated in a beat.


Does Seth’s Fool’s effect (that affect’s range) affect opponent’s when they are using triggers that have range requirements in their requirements?


No. Bonuses and penalties to range affect Attack Range(the number used to see if you hit during activation), it does not affect the range you are at in comparison to the opponent(which is what triggers that have range requirements are checking).


If Seth’s movement from Mimic causes the remainder of an opponent’s movement to move them past the edge of the arena, what happens? (this can happen against Paradox)


The opponent’s movement stops after Seth’s movement.


At what point in the movement resolution process (described in the rules reference) does Mimic’s passive effect occur?


It happens while movement is being executed. Each time the opponent enters a space while retreating, or before the opponent enters a space by retreating, Seth will Advance (in response to retreating) or Retreat (in response to advancing) the same distance they moved to enter that space (Seth will move 1 space at a time as the opponent enters each new space during their movement, unless the opponent moved multiple spaces to enter the new space by teleporting).2


Is Foresight a trigger?


No. Despite formatted like one it is only written like this to define it.
Shekhtur
         * Shekhtur’s Unique Ability’s ante trigger should have “for +1 Priority” as reminder text (Shektur receives +1 Priority from the token’s innate effect, and no additional from the Ante effect)
Tanis
         * Tanis’s Unique Ability’s Recycle effect should be replaced with the following: “Recycle: Withdraw a Puppet in an unoccupied space to place the other puppet from your supply into your space, then teleport to the space the withdrawn puppet left.”


How does Power/Range “become” the opponent’s with Playful’s Before triggers?


If Tanis’ is different than the Opponent’s, Tanis’ Power/Range is set to the same value as the Opponent’s Power/Range.


What does Playful copy if the opponent is missing certain stats or the stats are non-numerical?


If the opponent is missing a stat (such as an opponent that does not have a base), Tanis sees these as NA, which translates to 0, and Tanis’s Range/Power becomes 0.2


Ranges that exist but are non-numerical (Such as “Range is on the Staff”) cannot be copied. In this case, Playful’s effect fails, and Tanis retains her Range.


Does “your life cannot fall below 1” on Empathy Strings prevent an entire instance of Damage that would make Tanis fall below 1 life?


No. While Tanis has this effect, she will fully take all the damage, but when losing life, she will never reduce it below 1.


The rules say “your life cannot fall below 1” prevents any damage that was not taken, but Tanis’ Empathy Strings card says that “You still take all damage dealt.” Which is correct?


When the rules and a card contradict, follow the rules on the card. This means Tanis will fully take all the damage (for effects that care about the amount of damage dealt, like stunning), but when losing life, she will never reduce it below 1.


When does Empathy Strings’ When trigger apply?


After Tanis is hit, Empathy Strings applies a lingering effect to Tanis for the remainder of the beat. While Tanis has this effect, for the remainder of the attack step, any time damage from the attack that hit her would be inflicted on her, the same amount of damage (before considering damage reducing effects Tanis has) is also inflicted on the opponent.


Damage triggers are applied after damage is dealt to both characters.2


Is Possessed a trigger?


No. Despite formatted like one it is only written like this to define it.
Takeshi
         * Musashi should have +0~1 range on the reference to match the style (rather than +0 range)
         * Toothpick’s damage trigger should say “Push as far as possible…” rather than “Push as possible…”


If Takeshi becomes stunned during the middle of his Attack (due to Throw’s After trigger for instance), does his attack end, before completing any other parts of his attack?


No. A player's attack is only skipped due to being stunned if they are stunned before they start executing their attack.
Tatsumi


         * Note, none of these are functional changes, but for full clarity about how various positions affect Tatsumi’s effects, here all of them are written in the same format and unambiguously2:
         * Unique Ability
         * Juto is between you and the edge of the arena that is closer to you than any opponent: +0~1 Range, +1 Power
         * Juto is in the same same space as you: Armor 3
         * Juto is between you and any Opponent: +4 Guard
         * Juto is in the same space as any Opponent or between any Opponent and the edge of the arena that is closer to that opponent than you: +1 Priority
         * Riptide
         * When you are hit, if Juto is between you and the Opponent, the Opponent has -2 Power.
         * Wave
         * After, Optional: Shift Juto 1-6 towards the edge of the arena that is closer to the opponent than you.


When shifting Juto with Riptide, can Juto be shifted past Tatsumi and move further away from her?


Yes. Tatsumi’s position does not limit the number of spaces Juto can shift, the only limitation is the direction of the shift must be towards Tatsumi initially. 


Does armor received from a source other than Juto (for example John’s stoneskin) cause Juto to withdraw if it prevents damage?


Yes.


If the opponent is on the space Juto is in, what does Whirlpool’s start trigger do?


Neither pushing or pulling will move the opponent towards Juto, so both movement options are not possible and the movement fails.


What does Tatsumi “passively” having Guard/Armor mean when she takes damage multiple times in one beat?


The effect can be treated as Tatsumi gaining the Guard/Armor when she enters the related position, and losing any she has remaining when she leaves that position. This means that she can lose Guard/Armor due to taking damage, leave the position that was providing her with the Guard/Armor then re-enter the position and gain the full amount of Guard/Armor again. If she remains in the position, Guard/Armor depleted on an initial hit will still be depleted on subsequent hits.


When activating Empathic’s Start trigger, if Tatsumi teleports but does not teleport to Juto (due to replacement effects such as Containment), does she place Juto in the space she left?


No. Placing Juto in the space left is contingent on teleporting to Juto’s space.
Thessala
         * Deadlock should say  “Deplete all Trackers. Regain 8 Trackers, placing them on your traits, divided among Traits however you choose.” (instead of what it currently says)
         * Pre-Err Thessala’s unique ability should clarify that Trackers on her Traits are considered in her supply as well
         * Slaughterhouse should be marked as Thessala’s β Finisher (rather than α)
         * (Unleash)  Thessala’s unique ability card shows new pentagon evolution counters. It is intended that you use her old small circular evolution trackers in place of these counters in her new kit.


Can Thessala choose to “deplete trackers” on a Trait with no trackers when using Slaughterhouse?


Yes.
Trias
         * Trias’ unique ability should clarify that Embellishments are deactivated when they move to discards
         * Pre-Err Both of Jetstream’s Before triggers should say that Trias can only trash Embellishments in his supply
         * TTS Trias’ Unique Ability’s reveal trigger redundantly says to apply revealed Embellishments. This effect should be ignored; they are already applied when they are activated.
         * TTS-Print MM In print, both of Trias’ Unique Ability’s Antes state to “Selected a Beginning/Ending and set it face-down….” In TTS, the Beginning/Endings are not stated to be set face-down.


When Trias uses one of his unique ability’s Ante effects, should the opponent be told whether he is setting a Beginning or Ending?


Yes. Which Ante effect that is being used is public information.
Vanaah
         * (Unleash) Vanaah’s unique ability card shows a new “Divinity” token. It is intended that you use her old Divine Rush token in place of Divinity in her new kit. (both tokens have the same functional effect)


Does Vanaah’s Divinity in discard move with her discard attack pairs in addition to moving due to her Unique Ability’s recycle trigger?


No. Only attack pairs in discards move by default during recycle. The Unique Ability’s Recycle trigger is the only thing that moves Divinity in discards. Note that this ability occurs even if attack pairs do not move during recycle (such as when a finisher is played).
Vekyl
         * Pre-Err Both of Vekyl’s finishers should have a tiebreaker (^) on their priority.


Can Ghastly have both of it’s pull effects apply to the opponent, or is it just one or the other?


Both Pull effects can happen. They are both checked, in order, so if the first effect pulls and leave the opponent adjacent to a Wisp, the second pull effect happens as well.


Since Haunted offers a choice as a “Choose 1” effect, and not a choice within a single movement effect, can Vekyl choose an option that includes a movement that he is not able to do (for example, choose to “Retreat 1” while there are no spaces behind him)?


Yes. You only are forced to select an option you are able to perform when the options are presented within one movement effect or cost of an effect.


If Vekyl chooses the top effect of Haunted, but is unable to Teleport to a Wisp, does he still withdraw a Wisp?


Vekyl withdraws the wisp he teleports to, so if he fails to teleport, he will not withdraw a wisp. However, he will always get the +1 Power when selecting the top option.


If Vekyl applies Chip while the opponent is at 1 life, does he gain Power from Loyal’s Whenever effect?


Yes. Even though the chip is not causing life to be lost, it is still being applied.2
Victor
         * The “this attack has a tiebreaker” on Stroke of Midnight is referring to a priority tie breaker (^)
         * Victor adds a Transgression card to the game that is not depicted visually on his unique ability card


Can Lost change the range of an attack that has a * next to it’s range (cannot be modified)?


No. Ranges with * are set, and cannot be changed.
Voco


Hellraising’s Start trigger effect states “Retreat 1-2. Armor 2 if you are on a Zombie after this movement.” If the retreat fails, but Voco is left sitting on a Zombie, does he get the Armor?


No. Voco has to retreat and end that Retreat on a Zombie, to get the Armor 2.


If Voco’s Range is NA, is it considered 0, allowing Voco to place a Zombie on his own space with his unique ability?


No. NA range is not 0 range (it is no range at all), so the effect fails.


The rulebook mentioning that NA range can be considered 0 when it needs to be checked as a numerical value does not apply here as it’s value is not being checked(this effect checks where the range is, not what its value is). This rule only comes up when the value of range(or power) is being compared to another value. (such as “your maximum range greater than the opponent’s”)


If Voco uses The Chorus while playing dodge (making his range no longer be NA), can he hit and deal damage to the opponent?


No. Dodge states “This attack does not hit Opponents”, so it does not hit even if the opponent is within its attack range.
Wardlaw
         * TTS Massive’s trigger should say “Hit, Range 2: +2 Power” on the reference card to match the style (rather than “Hit, opponent is at maximum range: +2 Power”)
         * TTS Clothesline’s trigger should say “Before: Advance 2-3...” on the reference card to match the style (rather than “Before: Advance 3...”)
         * The rules reference provides step by step guide to applying movement replacement effects, which may be useful to reference when applying Dangerous’ passive effects


If an opponent is on the edge of the arena and has an effect that states they cannot be Pushed/Pulled, does that prevent Wardlaw’s UA’s “when you would apply a movement effect to an opponent already on the edge of the arena” ability?


No. Wardlaw still applies the movement, even if the movement is prevented.


Does the effect of Dangerous count as Wardlaw moving the opponent, and activate his UA effect if the opponent retreats into a wall?


No, it is still his Opponent moving, not Wardlaw moving the Opponent. Pushes and Pulls are the only way that Wardlaw moves opponents.


When Wardlaw gets a movement effect from an opponent’s ability, are these considered effects he “controls” for his unique ability? What about when an opponent controls one of Wardlaw’s effects (Arec’s Domination)?


All pushes and pulls that are applied to Wardlaw’s opponent’s, that are either an effect printed on Wardlaw’s cards or given to him by an opponent, are considered an effect controlled by Wardlaw.
Wendy
         * The Whenever trigger on Wendy’s Unique Ability should make it clear that her opponent controls whether they Advance or Retreat (Wendy does not control whether the Advance/Retreat happens)2
         * Pre-Err Wendy's unique ability’s Setup should say "Place Target C in your supply." Instead of "Place Target C in your depletion."


Can Wendy’s UA Whenever ability happen multiple times when shifting a Target marker multiple spaces with a single shift effect?


Yes. The Whenever ability interrupts other effects and resolves each time a target enters an opponent’s space, meaning if the opponent keeps moving, it can happen multiple times.


When Wendy has an option to shift a Target multiple different distances with a single effect, can she shift the target less than the maximum shift distance, see whether the opponent reacts with her UA’s whenever effect, then decide whether or not to continue shifting the target until it reaches the maximum shift distance?


No. Players must declare what movement option they will be selecting before they start moving.


Does an opponent have the option to Advance or Retreat (in the same direction the Target moved) after a Target is placed (rather than shifted) into their space by Suppressing?


Yes.


Once target C is placed on the board by Fire at Will!, can other “place” effects, other than Wendy’s finisher, place this marker again to move it (such as Suppresing’s End of beat effect)?


No. Wendy’s unique ability states that target C can only be “placed” by her finisher.


If a movement interruption effect causes a fighter to end their movement on a Target while Wendy is playing Warning, what happens?


External restraints are only considered during step 3 of the movement resolution process (see rules reference). If a legal option is selected during the movement resolution process it is executed, even if an interruption later causes it to execute a movement that otherwise would not have been legal (unless that movement involves moving beyond the edge of the arena). 2
Welsie
         * All instances of the word "Attack" should be replaced with "Attack Pair" on Welsie's styles, unique base, decision cards and unique ability (these effects affect attack pairs, not the attack step of the beat)2
         * The recursion section of Welsie's unique ability card should say the following instead of what it current says:
“Recursion: Recursion can be placed on your Attack Pair; when the Attack Pair cycles to discard 1, move Recursion on it to Discard 1 as well. When all cards in a Discard move to another location, Recursion in that Discard moves to the new location of the cards. Recursion moved to your Hand becomes depleted. Recursions in Discard Piles are considered to be in your supply (they can be spent and depleted).”2
         * Temporal should have a Stun Immune symbol in it’s guard box (rather than “+0”)
         * Time After Time should be marked as Welsie’s β Finisher (rather than α)
         * Pre-Err Welsie’s unique ability should clarify that Recursion in her discards are considered in her supply as well
         * Pre-Err Temporal should specify that the “This effect still works while in your discard” only applies to “recursion cannot be placed on this attack.” and not stun immunity.


What happens if Welsie uses the reveal trigger on Past or Present while a finisher is her attack?


The reveal trigger will have no effect. Welsie’s “set attack” (the two cards she set) no longer exist, so the swap cannot occur.


Can Temporal have Recursion on it if it Moves into a Discard pile that already has Recursion? (this can occur during Setup)


Yes. Temporal only prevents Recursion from being placed on it. It does not remove Recursion from locations it moves to. (Note that under normal circumstances, this can only happen during Setup where 1 Recursion is added to each Discard pile, then Temporal is placed into the discard pile.)




When an Attack Pair ceases to be an Attack Pair (such as Switch trashing itself) what happens to Recursion that was on that Attack Pair?


This Recursion is no longer associated with an Attack Pair, so it will no longer move. It will stay in Welsie’s supply (it can be moved to the supply area). Note that Quandry’s Hit trigger cannot deplete this Recursion since Quandry’s Hit trigger specifically only depletes Recursion on it or Welsie’s discards.2


Does Anomalous move card components other than styles and bases in discard piles (such as Dareios’s drinks)?


Yes.


When does Welsie decide and activate the triggers performed by Time After Time’s Hit trigger?


During Time After Time’s hit trigger, Welsie will decide the 1-2 triggers (must be different) she will perform, then she will resolve them one at a time in an order of her choosing. She cannot change her selection of triggers after starting to perform them.2
Xenitia
         * The When effect on Xenitia’s unique ability should instruct to trash force, not spend it
         * Exsanguinate should have a Stun Immune symbol in it’s guard box (rather than “0”)
         * Phlebotomy be marked as Xenitia’s β Finisher (rather than α)


Is Xenitia allowed to have 11 or more force during a beat due to her Ante?


Whenever a player gains force, putting them at 11 or higher force, they must immediately trash force until they have 10 force.


Can you reselect a Draw you already have activated to prevent your opponent from knowing you are keeping your current draw?
No, your Draw is only hidden during the Ante phase that you select it, and you cannot select a Draw you already have activated. So, if you wish to keep your current draw, your opponent knows that it is not changing.


Can Xenitia choose to spend 0 life with her Unique Ability’s second Ante effect to perform an Ante effect that does nothing?


No. Despite the effect offering spending 0 life as an option, an Ante cannot be used if it would have no effect, so a player may never select to spend 0 life with this Ante effect.


Zaamassal
         * Zamassal’s Unique ability card should say he has 6 Paradigms (rather than 5)


Can Zaamassal have multiple paradigms active?


No. Paradigms are forms, and becoming a form deactivates all other forms. Note that Gate Open is not a form, so activating it does not deactivate other forms.


Does Resilient’s “Lose all Armor” effect cause Zaamassal to lose the Armor it provides until he becomes Resilient again?


This effect only makes Zaamassal lose armor till the end of the current beat. The Armor on this form is passive, so it is always applied (with the exception of when an effect specifically states to ignore or lose it). Since “Lose all Armor” is a triggered effect, its effect (Zaamassal losing all his Armor) only lasts for the current beat.
Rules Reference and Glossary
If you are learning the game for the first time, use the rulebook provided by the game as this is not the complete rules for the game. This section is meant to act as a reference, and for edge cases where the ruling may seem ambiguous when trying to resolve with the game's provided rulebook.
Gameplay
Play Sequence
Every beat includes the following steps (“steps” are not an official game term, but are used in these detailed rules for clarifications), in the order listed below. Note that "Active Player" has been abbreviated to "A" and "Reactive Player" player has been abbreviated to "R". Trigger timings are indented, while other phases of the beat are not.
Set Phase
Ante Phase
A Reveal
R Reveal
Clash or set new Active Player
A Start
R Start
A Attack (Skip all of the steps in the following braces if A is stunned) {
                    A Before 
A Check Range
                    A Hit (Skip if A did not hit)
A inflicts attack Damage (Skip if A did not hit)
                A Damage (skip if no attack damage was dealt)
                    A After }
R Attack (Skip all of the steps in the following braces if R is stunned) {
                    R Before 
R Check Range
                    R Hit (Skip if R did not hit)
R inflicts attack Damage (Skip if R did not hit)
                R Damage (skip if no attack damage was dealt)
                    R After }
A End
R End
A Recycle
R Recycle
Discards Cycle


Trigger Timings (indented steps)
There are no effects that happen by default during these steps, rather these are the steps where players will activate the effects on their played attak pair or other active cards. More details on Triggers are provided after the Play sequence Section.


Note that for Start and End, Active and Reactive player is only checked at the start of these steps. So if Active player changes during these timings, the player who was Active at the start of these steps will still activate all of their triggers in the timing before the player who was the reactive player at the start of the step.
Set Phase 
During this phase, all players set a Style and Base face down in front of them. The combination of this style and base is a player’s attack pair. Once both players have placed their style and base facedown, this step ends.


Ante Phase 
During this phase players take turns, starting with the active player, performing Antes. Characters always have 3 Overload tiles, each of which provides the player with an Ante effect, though many characters have other Ante effects. Antes are optional, and a player may always pass (skipping their turn to ante) when it is their turn to Ante. Once both players have passed consecutively, this step ends and attack pairs are revealed.


Limited Antes are antes that can only be used once per beat.


Clash or Set New Active Player
If both players’ priority are equal and neither has a tiebreaker (^), a clash occurs. When a clash occurs, both players put the base that is currently part of their attack pair off to the side, and set a new base facedown to replace it. When both players have set their new base face down, players reveal their new base and go back to the A Reveal step. Note that Reveal triggers can only activate once per beat even if multiple Reveal steps occur.


If a clash occurs and either player has no bases in their hand, instead of putting their played base off to the side, players put their set aside cards back into their hand, and skip directly to the Active Player Recycle step.


If players have different priorities, or the same but one player has a tie breaker, the player with greater priority(or the player with tie breaker if priorities are equal) becomes active player. At this point players return all bases that they set aside due to clashes to their hand and move onto the next step.


If both players have tie breaker and equal priority, the active player does not change, players return all bases that they set aside due to clashes to their hand and move onto the next step (without changing who active player is).


Attack
The player checks whether they are stunned. If the player is not stunned, move to the next step of the beat (Before). If the player is stunned, all the steps that are part of their attack (Before, Check Range, Hit, inflict attack Damage, Damage and After) are skipped, and play moves to the next step of the beat (R Attack if this was A’s Attack or A End if this was R’s Attack).
Check Range
The player determines the number of spaces the opponent is away from the origin of the attack (their own character’s fighter is the origin unless otherwise stated). This is the range the attack is attempting to hit at, and if this range is included in the player’s Attack Range, the player hits (otherwise the player does not hit). If the player hit, for the remainder of the beat the player has hit the opponent, even if an effect would cause the opponent to leave a space in the player’s attack range. Once whether the player has hit or not has been determined, move onto the next step.


Some attacks specify a specific space(s) on the board as the Attack Range of the attack(usually related to the position of a marker). In this case, if the opponent is on a space in the Attack Range, the attack hits when checking range.


Inflict Attack Damage
The opponent is dealt damage equal to the player's Power.


Discards Cycle
All players take the cards in their own discard 2 and puts them in their hand. Then, each player takes the cards in discard 1 and places them in discard 2. Then, each player takes the attack pair they played this beat and places it in discard 1. Then, each player takes 1 Force counter from the Force counter pile. If a player has 7 or less life they take 1 additional force.


If a player, at any time, has 11 or more force, they trash force until they have 10 force.




 
Triggers
Triggers have 2 parts, conditions (before the colon) and effects (after the colon). In every trigger's requirements, a time when it will activate is specified.
When it is a player's "turn" to activate their triggers for the current timing, they must activate each trigger(one at a time, in any order of their choosing) that meets its conditions, before play progresses to the next step of the beat. Unless otherwise stated, triggers only check for events that happened during the current beat to satisfy their conditions. The "Optional" requirement gives the player the option to act as though the trigger is not meeting its requirements, allowing the player to move onto the next step of the beat whether they activated the Optional trigger or not.
Note that activating one trigger may cause another trigger in the same timing that originally did not meet its conditions to meet its requirements(or vice versa). In this way, the order that a player activates triggers may gain them access to or avoid activating other triggers.
When a trigger is activated, execute everything written in its effects. If an individual effect in a trigger effect is not possible to perform(such as moving to a space that is not available), the individual effect fails and is not executed (with the exception of regaining a resource, inflicting damage, inflicting chip and spending life, as all of these are done as much as possible if they cannot complete their full effect). Note that even if the entire effect of a trigger fails, the trigger has still activated.
Bonuses and penalties of triggers are static. If a trigger has a scaling effect (such as “+1 Power per space moved this beat”), the bonus/penalty is calculated and applied at the time the trigger is activated, and does not continue to scale afterwards. Unless otherwise stated, effects provided by triggers last until the end of the beat they are applied, then dissipate, with the exception of triggers that move, activate or deactivate components.
When and Whenever triggers do not have a set time that they occur during a beat, and will activate as soon as their conditions are met. When triggers are only activated the first time their conditions are met during a beat, while whenever triggers activate each time their condition is met. If the condition is during a “When you are Hit…” or “When you take Damage…”, finish the current step of the beat, then activate all of the When and Whenever triggers that conditions were met before starting the next step. If the trigger says “When/Whenever you would…” activate it before the condition it checks for. In all other cases activate the When/Whenever trigger the moment it’s conditions are met (interrupting the effect that met its condition).
If multiple players have When or Whenever triggers activating at the same time outside of a player’s attack, the active player activates all of theirs, then the reactive player activates all of theirs. If multiple When or Whenever triggers happen during an attack, the attacking player resolves thier’s first, then the other player does. The player activating their triggers chooses their order if they have multiple.
[Opponent] triggers (and Antes) are not activated by the character that has the trigger. Rather, players activate their opponent’s [Opponent] triggers.
If an effect on a card does not have a timing (Start, Before, When, Whenever…) it is a passive effect (these effects are bolded). Passive effects are active at all times while the cards they are printed on are active. 
Movement
Every individual movement effect (each individual instance of a movement stated in an effect (note that the word “or” combines two different movements into options for one movement effect)), the following steps are taken. Spaces occupied by a fighter are ignored and skipped over when determining and executing movement.
         1. Determine all possible movement options that are possible within the constraints that the movement effect provides, ignoring any external constraints (the edge of the board and other effects on the character using the movement effect are considered external constraints), creating a list of possible movements, each with a single distance and type of movement.
         2. Apply any effects that alter movement effects (Such as changing distance or type of movement or replacing movement with another effect. Note: preventing movement is not considered during this step; it is applied in step 4.).
         3. Apply external constraints, removing each impossible movement option on the list (such as the edge of the board or effects that prevent entering certain spaces).
         1. Note, rarely, a movement effect will have “0” printed in the range of distances. This is the only case, when 0 distance is a valid option to select. In all other cases, the space players occupy are ignored (both as potential options and when resolving movement).
         4. The player activating the movement effect selects one of the options still available on the list and executes that movement.


If multiple effects need to be applied during the same step of movement, follow typical ordering detailed on page 6 of the rulebook.
With all movements, the distance and direction that player will move is determined before executing the movement, so interrupts (such as “When/If an opponent enters…”) do not cause a movement to recalculate its movement effect. If an interruption effect ever would cause the remainder of a fighter’s movement to move beyond the edges of the arena, stop the movement (after the interruption effect resolves).
There are 4 basic types of movement:
Retreat:  Move the specified number of spaces away from your opponent.
Advance: Move the specified number of spaces in the direction of your opponent (determine direction before any movement occurs). The opponent's space is skipped over, during this movement (and does not count as space moved).
Push: Move the opponent the specified number of spaces away from you.
Pull: Move the opponent the specified number of spaces in your direction (determine direction before any movement occurs). Your space is skipped over during this movement (and does not count as space moved).
Other movement effect exist that incorporate the above movement effects;
Teleport: Advance or Retreat but the only space you enter during this effect is the newly occupied space (rather than each space between your start and end location like other Advance/Retreat effects). This type of movement still only causes characters to only enter the newly occupied space even if the direction or distance is replaced.
As far as possible: Sometimes a movement effect will state “as far as possible” after the movement options (such as “Retreat 1-2, as far as possible”). This phrase indicates that although all movements in the stated options are possible, during step 4 (not during step 1), the player must select the option that will move the furthest in the direction they are selecting. (In most cases the effect “Retreat 2” and the effect “Retreat 1-2, as far as possible” are identical, the player must retreat 2 spaces. However, when the player is only able to retreat 1 space, “Retreat 2” will fail and the player will not move, where “Retreat 1-2, as far as possible”, will still have the player retreat 1 space.)
Close: Advance 0-X (where X is the Close value), as far as possible. Additionally, while executing this movement apply the following effect: “If you would advance past the opponent, instead stop your movement.”
Shift: Move the marker the specified number of spaces. (spaces containing other components are not skipped)
Place: Move the marker directly to the specified location (any space on the board if not specified).
Game End
The game ends immediately if either player’s life is 0 or lower. The player with greater life is the winner (this should always be the player that’s life is above 0).


If an effect states that a player is “defeated”, the game also ends immediately with a loss for the defeated player, ignoring life totals.


The game can also end due to a Time Over:


At the end of the Recycle phase, if there is no Force left in the Force Counter Pile, the game will end at the conclusion of the next beat, and the player with greater life is the winner. If both players have the same life total in this situation, the current Reactive player is the winner.
Multiplayer
Effects often refer to “The Opponent”. In multiplayer, “the opponent” is the closest opponent in a given direction. If there are opponents on both sides of a player, the player chooses which direction they will use to designate “the opponent”. Who “the opponent” is, is rechecked for each individual effect.


During the Check Range step, if there are opponents in their range in both directions, players may choose which direction they will be hitting. If multiple opponents are in the players range, the attack hits the closest opponent to the origin of their attack in their range (an opponent sitting on the origin of the attack will always be closest if the origin is in the attack range). If an opponent is in range in either direction, a player must choose a direction that includes an opponent in their range.


A team may only activate an [Opponent] trigger or ante once per beat.


Glossary
Avoid Attacks: A player with this status cannot be hit by attacks (they can still be affected by all effects that do not relate to hitting the opponent).


Chip: This effect reduces the opponent’s life by the specified amount. If life reduction would reduce the opponent’s life to lower than 1, it reduces their life to 1 instead.


Discard: All components that are discarded during a beat are placed into discard 1 at the end of the recycle step (after the things that were in Discard 1 have moved to discard 2).


Eliminate: A fighter is Eliminated when their life becomes 0 or less. Eliminating a fighter sets their life to 0.


Fixed Stat: Sometimes a stat will be marked with a *. This means that that stat is set at that value and cannot be modified or replaced by any other effect.


Ignore Armor: When a fighter is inflicted damage by an attack of an opponent with this status, they consider themself to have 0 Armor, rather than their actual Armor. All of their Armor is retained if they were to be inflicted damage again during the current beat.


Ignore Guard: When a fighter is inflicted damage by an attack of an opponent with this status, they consider themself to have 0 Guard, rather than their actual Guard.


Inflict Damage: This effect reduces the opponents Armor, then once the opponent’s Armor is 0, reduces the opponent’s health by the specified amount. When a fighter is inflicted damage, if the amount of damage that has been inflicted on the fighter exceeds their Guard, the fighter is stunned.


Moved: A character has “moved” if they Advanced, Retreated, was Pushed or was Pulled.


Pick Up: This takes the specified Styles or Bases and puts them into your hand(from whatever location they are in)


Range: There are two different things referred to as “Range” in BattleCON, (position)Range and Attack Range. The individual meaning of each is listed below.
(position)Range: This refers to the number of spaces between two things on the board. If two things are on the same space, their range to each other is 0, if they are on adjacent spaces their range to each other is 1, and so on…
Unless otherwise specified, or written as one of the exceptions listed below in the description of “Attack Range”, if an effect mentions “range”, it refers to the range between the character with the effect and their opponent. Sometimes effects will care about other ranges such as “Avoid attacks at Range 1”, which cares about the range between the character with this ability and the origin of attacks that are checking to see if they hit them. (in most cases the origin of attacks will be their opponent, but some effects change that)
Attack Range: This refers to the spaces an attack will hit when checking to see if it hits.
Often this will be a space at a particular (position)Range from the origin of the attack (origin of the attack is usually position of the character performing the attack, but some abilities will change that) but sometimes it will be specific spaces on the board. The attack range of an attack is listed in the top “Range” boxes of the style and base.
The use of “range” in an effect is usually referring to (position)Range, with the following exceptions where it is referring to Attack Range:
         * The effect states “attack Range”
         * The effect infers that the range belongs to character, such as “Your range becomes +0~6”
         * The effect is applying a numerical modifier to Range, such as “+0~2 Range”. In this case it is adding this modifier to the attack Range of the character that has the effect (unless otherwise stated)


Recover: This allows a fighter to put a component they trashed back into their supply.


Regain Life: This causes a player to increase their life by the specified amount. If this would raise a player’s life to higher than their starting life, their life becomes their starting life instead.


Stun Immunity: A player with this status cannot be stunned.


Vulnerable: Opponents of a fighter with this status always ignore this fighter’s Guard and Armor.
