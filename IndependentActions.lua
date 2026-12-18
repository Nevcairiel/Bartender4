-- Independent button contents for Both mode. These never use WoW action slots.
local _, Bartender4 = ...
local ActionBar = Bartender4.ActionBar
local module = Bartender4:GetModule("ActionBars")
local LAB = LibStub("LibActionButton-1.0")
local supported = { empty = true, spell = true, item = true, macro = true }

function module:GetIndependentActions(id)
	local spec = C_SpecializationInfo and C_SpecializationInfo.GetSpecialization() or 0
	local storage = self.db.char.independentActions
	storage[spec] = storage[spec] or {}
	storage[spec][id] = storage[spec][id] or {}
	return storage[spec][id]
end

function module:RegisterIndependentActions()
	if self.independentActionsRegistered then return end
	self.independentActionsRegistered = true
	LAB:RegisterCallback("OnButtonContentsChanged", function(_, button, state, kind, value)
		local bar = button.bt4IndependentBar
		if not bar or not bar.independentActions or not supported[kind] then return end
		state = tostring(state)
		local storage = bar.independentActions
		storage[state] = storage[state] or {}
		storage[state][button.bt4IndependentIndex] = kind ~= "empty" and { kind = kind, value = value } or nil
		if not next(storage[state]) then storage[state] = nil end
	end)
end

function ActionBar:RestoreIndependentButton(button, state, index)
	state = tostring(state)
	local page = self.independentActions[state]
	local action = page and page[index]
	button:SetState(state, action and action.kind or "empty", action and action.value)
	button.bt4IndependentBar = self
	button.bt4IndependentIndex = index
	if not button.bt4IndependentDrag then
		-- LibActionButton's non-action drop handler does not validate cursor types.
		-- Only accept types supported by its direct spell/item/macro buttons.
		local receiveDrag = button:GetAttribute("OnReceiveDrag")
		button:SetAttribute("OnReceiveDrag", [[
			local kind = ...
			if kind ~= "spell" and kind ~= "item" and kind ~= "macro" then return false end
		]] .. receiveDrag)
		button.bt4IndependentDrag = true
	end
end
