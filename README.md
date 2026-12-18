# Bartender4: native action bar support

This branch adds a per-bar **Native / Bartender / Both** selector as an accessibility feature. Its purpose is to let players use Blizzard's **Press and Hold Casting** while continuing to use Bartender4 for the rest of their action bars.

Repeatedly pressing a spell key, such as Wrath, can cause wrist pain or make the game difficult to play for people with limited mobility. Blizzard's built-in hold-to-cast feature reduces the need for repeated key presses, but that functionality is currently unavailable to addon-created action buttons. This change preserves Blizzard's native buttons where needed so players can use the game's own accessibility feature.

## Bar types

- **Native:** Leave the corresponding Blizzard bar available and do not create its Bartender replacement.
- **Bartender:** Use Bartender's replacement and hide the corresponding Blizzard bar, preserving the existing default behavior.
- **Both:** Leave the Blizzard bar available alongside its Bartender replacement. Players choose how to size, position, and bind each bar. Bartender buttons have independent spell, item, and macro contents, saved per character and specialization; they start empty and do not change native action slots. Each paging state has its own contents. Native buttons continue to handle vehicle and override actions.

Open `/bt`, select a supported action bar, and choose **General Settings > Bar Type**. Run `/reload` after changing the type. Enable **Press and Hold Casting** in WoW's settings and use the native button for the spell you want to repeat. Native bar visibility and layout remain controlled by WoW's action bar settings and Edit Mode where available. In Both mode, standard WoW action bar bindings remain attached to Blizzard's native buttons. Use Bartender's keybinding mode to assign separate keys directly to Bartender buttons. Existing bindings are not automatically migrated; assigning the same key to a different button replaces its previous assignment.

The selector is available for the eight standard action bars on supported modern clients, including Forever. Bonus and class paging bars do not have separate native counterparts. This feature uses Blizzard's existing casting behavior; it does not implement repeated casting in addon code or enable hold-to-cast on Bartender buttons.
