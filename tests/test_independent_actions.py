"""Exercise Both-mode contents without allocating shared WoW action slots."""
from pathlib import Path
import unittest
try:
    from lupa.lua51 import LuaRuntime
except ImportError:
    LuaRuntime = None

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipIf(LuaRuntime is None, "Install lupa to run Lua behavior tests")
class IndependentActionTests(unittest.TestCase):
    def setUp(self):
        self.lua=LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute("""
            spec=1
            C_SpecializationInfo={GetSpecialization=function() return spec end}
            C_ActionBar={GetVehicleBarIndex=function() end,GetOverrideBarIndex=function() end,GetTempShapeshiftBarIndex=function() end}
            UIParent={}
            min=math.min
            format=string.format
            callbacks={}
            LAB10={RegisterCallback=function(_,event,fn) callbacks[event]=fn end}
            function LibStub() return LAB10 end
            module={db={char={independentActions={}}},ReassignBindings=function() end}
            addon={ActionBar={},Features={MainlineBarLayout=true},IsNativeBar=function() return true end,GetModule=function() return module end}
            function LAB10:CreateButton(id,name,parent)
                return {states={},attributes={OnReceiveDrag='return false'},
                    SetState=function(self,state,kind,value) self.states[tostring(state)]={kind=kind,value=value} end,
                    GetAttribute=function(self,key) return self.attributes[key] end,
                    SetAttribute=function(self,key,value) self.attributes[key]=value end,
                    SetParent=function() end,Show=function() end,Hide=function() end,
                    UpdateAction=function() end,GetSize=function() return 36,36 end}
            end
            bar=setmetatable({id='1',module=module,config={buttons=2,buttonOffset=0},
                SetupSmartButton=function() end,UpdateButtonLayout=function() end,SetGrid=function() end,
                SetClickThrough=function() end,UpdateSelfCast=function() end},{__index=addon.ActionBar})
        """)
        self.lua.execute((ROOT/'IndependentActions.lua').read_text(),'test',self.lua.globals().addon)
        source=(ROOT/'ActionBar.lua').read_text()
        start=source.index('function ActionBar:UpdateButtons(')
        end=source.index('--[[', start)
        self.lua.execute('local Bartender4=addon; local ActionBar=addon.ActionBar; local LAB10=LAB10; local customExitButton={}\n'+source[start:end])
        self.lua.execute('module:RegisterIndependentActions(); bar:UpdateButtons()')

    def test_independent_contents_survive_recreation_and_specialization_switch(self):
        self.lua.execute("""
            local first=bar.buttons[1]
            assert(first.states['0'].kind=='empty')
            callbacks.OnButtonContentsChanged(nil,first,'0','spell',5176)
            bar.buttons=nil
            bar:UpdateButtons()
            assert(bar.buttons[1].states['0'].kind=='spell')
            assert(bar.buttons[1].states['0'].value==5176)
            spec=2
            bar:UpdateButtons()
            assert(bar.buttons[1].states['0'].kind=='empty')
            callbacks.OnButtonContentsChanged(nil,bar.buttons[1],'0','item','item:6948')
            spec=1
            bar:UpdateButtons()
            assert(bar.buttons[1].states['0'].value==5176)
            callbacks.OnButtonContentsChanged(nil,bar.buttons[1],'0','empty',nil)
            bar.buttons=nil
            bar:UpdateButtons()
            assert(bar.buttons[1].states['0'].kind=='empty')
        """)

    def test_persisted_contents_restore_after_reload(self):
        self.lua.execute("""
            callbacks.OnButtonContentsChanged(nil,bar.buttons[1],'0','spell',5176)
            -- Recreate the module's character storage, as SavedVariables does.
            local function copy(source)
                local result={}
                for k,v in pairs(source) do result[k]=type(v)=='table' and copy(v) or v end
                return result
            end
            module.db.char=copy(module.db.char)
            bar.buttons=nil
            bar.independentActions=nil
            bar:UpdateButtons()
            assert(bar.buttons[1].states['0'].value==5176)
        """)

    def test_no_shared_slots_and_paging_is_independent(self):
        self.lua.execute("""
            for _,button in ipairs(bar.buttons) do
                for _,action in pairs(button.states) do assert(action.kind~='action') end
            end
            callbacks.OnButtonContentsChanged(nil,bar.buttons[1],'7','macro',3)
            bar.buttons=nil
            bar:UpdateButtons()
            assert(bar.buttons[1].states['7'].value==3)
            assert(bar.buttons[1].states['0'].kind=='empty')
            local other=module:GetIndependentActions('6')
            assert(next(other)==nil)
            local before=bar.independentActions
            callbacks.OnButtonContentsChanged(nil,bar.buttons[1],'0','action',1)
            assert(before['0']==nil)
        """)

    def test_bartender_only_keeps_shared_action_slots(self):
        self.lua.execute("""
            addon.IsNativeBar=function() return false end
            bar:UpdateButtons()
            assert(bar.buttons[1].states['0'].kind=='action')
            assert(bar.buttons[1].states['0'].value==1)
            assert(bar.buttons[2].states['0'].value==2)
        """)


if __name__=='__main__':
    unittest.main()
