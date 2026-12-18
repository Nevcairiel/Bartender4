"""Behavior checks for native, Bartender, and Both modes (requires lupa)."""
from pathlib import Path
import unittest
try:
    from lupa.lua51 import LuaRuntime
except ImportError:
    LuaRuntime = None

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipIf(LuaRuntime is None, "Install lupa to run Lua behavior tests")
class BarModeTests(unittest.TestCase):
    def setUp(self):
        self.lua = LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute("""
            addon = {GameType={Mainline=true, Classic=false}, db={profile={barTypes={}}}}
            C_AddOns={IsAddOnLoaded=function() return false end}
            function CreateFrame()
                return {hidden=0, unregistered=0,
                    Hide=function(self) self.hidden=self.hidden+1 end,
                    UnregisterAllEvents=function(self) self.unregistered=self.unregistered+1 end,
                    SetAttribute=function() end, SetParent=function() end}
            end
            MainActionBar=CreateFrame()
            ActionButton1=CreateFrame()
            ActionButton1.bar=MainActionBar
        """)
        self.lua.execute('local _, Bartender4 = ...\n' + (ROOT/'HideBlizzard.lua').read_text().split('local _, Bartender4 = ...',1)[1], 'test', self.lua.globals().addon)

    def test_native_bartender_and_both(self):
        for mode, expected, native, only in [(None, 'bartender', False, False),
                                            ('native', 'native', True, True),
                                            ('both', 'both', True, False)]:
            with self.subTest(mode=mode):
                self.setUp()
                self.lua.globals().addon.db.profile.barTypes[1] = mode
                self.lua.execute('addon:HideBlizzard()')
                addon=self.lua.globals().addon
                self.assertEqual(addon.GetBarMode(addon,1),expected)
                self.assertEqual(addon.IsNativeBar(addon,1),native)
                self.assertEqual(addon.IsNativeOnlyBar(addon,1),only)
                self.assertEqual(self.lua.globals().MainActionBar.hidden, 0 if native else 1)
                self.assertEqual(self.lua.globals().ActionButton1.unregistered, 0 if native else 1)

    def test_mode_change_waits_for_reload(self):
        self.lua.execute("""
            addon.db.profile.barTypes[1]='both'
            addon:HideBlizzard()
            addon.db.profile.barTypes[1]='native'
            assert(addon:GetBarMode(1)=='native')
            assert(addon:IsNativeBar(1))
            assert(not addon:IsNativeOnlyBar(1))
        """)

    def test_unsupported_clients_keep_default_behavior(self):
        self.lua.execute("""
            addon.GameType.Mainline=false
            addon.db.profile.barTypes[1]='both'
            addon:HideBlizzard()
            assert(not addon:SupportsNativeBar(1))
            assert(not addon:IsNativeBar(1))
            assert(MainActionBar.hidden==1)
            assert(ActionButton1.unregistered==1)
        """)

    def test_options_do_not_mutate_shared_templates(self):
        source=(ROOT/'Options/ActionBar.lua').read_text()
        self.lua.execute("""
            L=setmetatable({}, {__index=function(_,key) return key end})
            optionsModule={options={['1']={},['2']={},['6']={}}}
            function addon:RegisterActionBarOptions() end
            template={general={type='group',args={enabled={type='toggle'}}}}
        """)
        self.lua.execute('local Bartender4=addon; local module=optionsModule;\n'+source[source.index('function module:CreateBarOption'):])
        self.lua.execute("""
            addon.db.profile.barTypes[1]='native'
            addon:HideBlizzard()
            optionsModule:CreateBarOption(1,template)
            assert(optionsModule.options['1'].args.general.args.enabled==nil)
            assert(template.general.args.enabled~=nil)
            optionsModule:CreateBarOption(6,template)
            assert(optionsModule.options['6'].args.general.args.enabled~=nil)
            assert(template.general.args.implementation==nil)
            optionsModule:CreateBarOption(2,template)
            assert(optionsModule.options['2'].args==template)
        """)

    def test_both_leaves_native_keys_and_uses_direct_bartender_targets(self):
        source = (ROOT/'ActionBars.lua').read_text()
        self.lua.execute("""
            Bartender4=addon
            BT4ActionBars={}
            BINDING_MAPPINGS={[1]='ACTIONBUTTON%d'}
            function InCombatLockdown() return false end
            min=math.min
            cleared, overrides=0,0
            function ClearOverrideBindings() cleared=cleared+1 end
            function SetOverrideBindingClick() overrides=overrides+1 end
            function GetBindingKey(command)
                if command=='ACTIONBUTTON1' then return '1' end
            end
            BT4ActionBars.actionbars={[1]={buttons={{GetName=function() return 'BT4Button1' end}}}}
            addon.StateBar={Create=function()
                return {SetScript=function() end, RegisterEvent=function() end, ApplyConfig=function() end}
            end}
            ActionBar_MT={}
            function BT4ActionBars:GetBarName() return 'Bar 1' end
            function BT4ActionBars:CreateBarOption() end
        """)
        helper=source[source.index('local function MigrateKeybindBindings'):source.index('function BT4ActionBars:HousingStateChanged')]
        bindings=source[source.index('local s_inReassignBindings'):source.index('BT4ActionBars.BLIZZARD_BAR_MAP')]
        create=source[source.index('function BT4ActionBars:Create(id,'):source.index('function BT4ActionBars:DisableBar')]
        self.lua.execute(helper + bindings + create)
        self.lua.execute("""
            addon.db.profile.barTypes[1]='both'
            addon:HideBlizzard()
            BT4ActionBars:ReassignBindings()
            assert(cleared==1 and overrides==0)
            local both=BT4ActionBars:Create(1,{},'ACTIONBUTTON%d')
            assert(both.bindingmapping==nil)
            addon.db.profile.barTypes[1]=nil
            addon:HideBlizzard()
            BT4ActionBars:ReassignBindings()
            assert(cleared==2 and overrides==1)
            local bartender=BT4ActionBars:Create(1,{},'ACTIONBUTTON%d')
            assert(bartender.bindingmapping=='ACTIONBUTTON%d')
        """)


if __name__ == '__main__':
    unittest.main()
