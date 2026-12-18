--[[
	Copyright (c) 2009-2022, Hendrik "Nevcairiel" Leppkes < h.leppkes at gmail dot com >
	All rights reserved.
]]
local _, Bartender4 = ...

local function hideActionBarFrame(frame, clearEvents)
	if frame then
		if clearEvents then
			frame:UnregisterAllEvents()
		end

		-- remove some EditMode hooks
		if frame.system then
			-- purge the show state to avoid any taint concerns
			Bartender4.Util:PurgeKey(frame, "isShownExternal")
		end

		-- EditMode overrides the Hide function, avoid calling it as it can taint
		if frame.HideBase then
			frame:HideBase()
		else
			frame:Hide()
		end
		frame:SetParent(Bartender4.UIHider)
	end
end

local function hideActionButton(button)
	if not button then return end

	button:Hide()
	button:UnregisterAllEvents()
	button:SetAttribute("statehidden", true)

	-- on classic severing the link for some reason causes more events to fire, and the client to stall a bit
	if not Bartender4.GameType.Classic then
		button.bar = nil
	end
end

-- Only real Blizzard action bars have a native counterpart. Ownership is fixed
-- at login: hiding a Blizzard button removes events that cannot safely be restored.
Bartender4.NativeActionBarMap = {
	[1] = { "MainActionBar", "ActionButton" },
	[6] = { "MultiBarBottomLeft", "MultiBarBottomLeftButton" },
	[5] = { "MultiBarBottomRight", "MultiBarBottomRightButton" },
	[3] = { "MultiBarRight", "MultiBarRightButton" },
	[4] = { "MultiBarLeft", "MultiBarLeftButton" },
	[13] = { "MultiBar5", "MultiBar5Button" },
	[14] = { "MultiBar6", "MultiBar6Button" },
	[15] = { "MultiBar7", "MultiBar7Button" },
}

function Bartender4:SupportsNativeBar(id)
	return self.GameType.Mainline and self.NativeActionBarMap[tonumber(id)] ~= nil
end

function Bartender4:GetBarMode(id)
	local mode = self.db.profile.barTypes[tonumber(id)]
	if mode == "native" then return "native" end
	if mode == "both" then return "both" end
	return "bartender"
end

function Bartender4:IsNativeOnlyBar(id)
	return self.activeBarModes and self.activeBarModes[tonumber(id)] == "native" or false
end

function Bartender4:IsNativeBar(id)
	local mode = self.activeBarModes and self.activeBarModes[tonumber(id)]
	return mode == "native" or mode == "both"
end

function Bartender4:HideBlizzard()
	-- Hidden parent frame
	local UIHider = CreateFrame("Frame")
	UIHider:Hide()
	self.UIHider = UIHider

	self.activeBarModes = {}
	for id, bar in pairs(self.NativeActionBarMap) do
		local mode = self:SupportsNativeBar(id) and self:GetBarMode(id) or "bartender"
		self.activeBarModes[id] = mode
		local native = mode == "native" or mode == "both"
		if not native then
			hideActionBarFrame(_G[bar[1]], id ~= 1)
			if id == 1 then
				hideActionBarFrame(MainMenuBar, false) -- <= 11.2.5
			end
			for i = 1, 12 do
				hideActionButton(_G[bar[2] .. i])
			end
		end
	end

	hideActionBarFrame(MicroButtonAndBagsBar, false)
	hideActionBarFrame(StanceBar, true)
	hideActionBarFrame(PossessActionBar, true)
	hideActionBarFrame(MultiCastActionBarFrame, false)
	hideActionBarFrame(PetActionBar, true)
	hideActionBarFrame(StatusTrackingBarManager, false)
	hideActionBarFrame(BagsBar, true)
	hideActionBarFrame(MicroMenu, true)
	hideActionBarFrame(MicroMenuContainer, true)

	if MicroMenu and MicroMenu.BorderArt and MicroMenu.BackgroundArt then
		MicroMenu.BorderArt:Hide()
		MicroMenu.BackgroundArt:Hide()
	end

	-- these events drive visibility, we want the MainMenuBar to remain invisible
	if MainMenuBar and not self:IsNativeBar(1) then -- <= 11.2.5
		MainMenuBar:UnregisterEvent("PLAYER_REGEN_ENABLED")
		MainMenuBar:UnregisterEvent("PLAYER_REGEN_DISABLED")
		MainMenuBar:UnregisterEvent("ACTIONBAR_SHOWGRID")
		MainMenuBar:UnregisterEvent("ACTIONBAR_HIDEGRID")
	end

	if C_AddOns.IsAddOnLoaded("Blizzard_NewPlayerExperience") then
		self:NPE_LoadUI()
	elseif NPE_LoadUI ~= nil then
		self:SecureHook("NPE_LoadUI")
	end
end

function Bartender4:NPE_LoadUI()
	if not (Tutorials and Tutorials.AddSpellToActionBar) then return end

	-- Action Bar drag tutorials
	Tutorials.AddSpellToActionBar:Disable()
	Tutorials.AddClassSpellToActionBar:Disable()

	-- these tutorials rely on finding valid action bar buttons, and error otherwise
	Tutorials.Intro_CombatTactics:Disable()

	-- enable spell pushing because the drag tutorial is turned off
	Tutorials.AutoPushSpellWatcher:Complete()
end
