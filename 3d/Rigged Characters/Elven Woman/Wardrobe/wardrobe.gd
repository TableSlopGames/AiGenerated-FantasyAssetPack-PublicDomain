extends RefCounted
## One instance per imported Elven Woman. The player keeps its own skeleton and animations.
const _DONOR := "Mattilda"
const _SLOTS := ["face", "chest", "necklace", "bracers", "belt", "leggings", "boots"]
const _FACE := ["Luna_Face", "Elf Eyes | skinned", "Left pointed elf ear", "Right pointed elf ear"]
const _BODY := "Elf Body | skinned"
const _HIDE := {
    "chest": ["Linen undergarment | gathered bandeau", "Linen undergarment | gathered bandeau | tied linen cords"],
    "leggings": ["Linen undergarment | high-cut briefs", "Linen undergarment | high-cut briefs | tied linen cords"],
    "boots": ["Luna_Toenails"]
}
const _GARMENTS := {
    "chest": ["Sage tunic", "Stitched leather bodice", "Layered leaf mantle", "Oak scale pauldron L", "Oak scale pauldron R", "Gathered sleeve L", "Gathered sleeve R"],
    "bracers": ["Archery bracer L", "Archery bracer R"],
    "leggings": ["Continuous travel trousers", "Split linen overskirt", "Rowan skirt panels"],
    "boots": ["Laced boot L", "Laced boot R", "Boot sole and toe L", "Boot sole and toe R"]
}
const _ZONES := {"chest": "Torso", "bracers": "Forearms", "leggings": "Legs", "boots": "Feet"}
var _character: Node
var _skeleton: Skeleton3D
var _base: Dictionary = {}
var _original_face: Dictionary = {}
var _original_visibility: Dictionary = {}
var _library: Dictionary = {}
var _shown: Dictionary = {}
var _selected: Dictionary = {}

func _init(character: Node) -> void:
    _character = character

func _prepare() -> bool:
    if not _library.is_empty():
        return true
    var required := [_BODY] + _FACE
    for items in _HIDE.values():
        required.append_array(items)
    for name in required:
        var part := _character.find_child(name, true, false) as MeshInstance3D
        if part == null or part.mesh == null or part.skin == null:
            push_error("Expected an imported Elven Woman mesh named " + name)
            return false
        _base[name] = part
    _skeleton = _base[_BODY].get_node_or_null(_base[_BODY].skeleton) as Skeleton3D
    if not _skeleton or _skeleton.get_bone_count() != 263:
        push_error("The wardrobe requires the compatible Elven Woman skeleton.")
        return false
    var catalog := preload("Mattilda.glb").instantiate()
    var assets := {}
    for source in catalog.find_children("*", "MeshInstance3D", true, false):
        if source.mesh == null or source.skin == null:
            catalog.free()
            return false
        assets[String(source.name)] = [source.mesh, source.skin]
    catalog.free()
    if not assets.has("Luna_Face") or _base.Luna_Face.find_blend_shape_by_name("Blink") < 0:
        return false
    _library = assets
    return true

func _pieces(slots: Dictionary) -> Array:
    var names := []
    for slot in _GARMENTS:
        if slots.has(slot):
            for part in _GARMENTS[slot]:
                var cropped: bool = slot == "chest" and not slots.has("leggings") and part in ["Sage tunic", "Stitched leather bodice"]
                names.append("Druid | " + part + (" Linen" if cropped else ""))
    if slots.has("leggings") and not slots.has("boots"):
        names.append("Mattilda Trouser Bindings")
    if slots.has("belt"):
        var suffix := "" if slots.has("leggings") else " Linen"
        for item in ["Crossed belt and buckle", "Acorn satchel", "Herb purse"]:
            names.append("Druid | " + item + suffix)
    if slots.has("necklace"):
        var fit := "" if slots.has("chest") else " Linen"
        names.append("Mattilda Pendant" + fit)
        names.append("Mattilda Chain" + fit)
    elif slots.has("chest"):
        names.append("Mattilda Cord Clasp")
    if slots.has("face") or slots.has("chest") or slots.has("leggings") or slots.has("boots") or slots.has("bracers"):
        names.append("Coverage Head" if slots.has("face") else "Coverage Player Head")
        names.append("Coverage Hands")
        if not (slots.has("chest") and slots.has("leggings")):
            names.append("Coverage Waist")
        for slot in _ZONES:
            if not slots.has(slot):
                names.append("Coverage " + _ZONES[slot])
    return names

func _change_face(enabled: bool) -> void:
    var face: MeshInstance3D = _base.Luna_Face
    var blink := face.get_blend_shape_value(face.find_blend_shape_by_name("Blink"))
    for name in _FACE:
        var node: MeshInstance3D = _base[name]
        if enabled:
            _original_face[name] = [node.mesh, node.skin]
        var resources: Array = _library[name] if enabled else _original_face[name]
        node.mesh = resources[0]
        node.skin = resources[1]
    if not enabled:
        _original_face.clear()
    face.set_blend_shape_value(face.find_blend_shape_by_name("Blink"), blink)
    for player in _character.find_children("*", "AnimationPlayer", true, false):
        player.clear_caches()

func _cover(name: String, hide: bool) -> void:
    var part: MeshInstance3D = _base[name]
    if hide and not _original_visibility.has(name):
        _original_visibility[name] = part.visible
        part.visible = false
    elif not hide and _original_visibility.has(name):
        part.visible = _original_visibility[name]
        _original_visibility.erase(name)

## Pass "Mattilda" to equip. Omit the second argument to restore this slot.
func set_piece(slot: String, selection: String = "") -> bool:
    if not is_instance_valid(_character) or slot not in _SLOTS or selection not in ["", _DONOR]:
        return false
    if _selected.has(slot) == (selection == _DONOR):
        return true
    if not _prepare():
        return false
    var next := _selected.duplicate()
    if selection == "":
        next.erase(slot)
    else:
        next[slot] = selection
    var needed := _pieces(next)
    if not _library.has_all(needed) or not _library.has_all(_FACE):
        push_error("Incomplete Mattilda wardrobe catalog.")
        return false
    for key in _shown.keys():
        if key not in needed:
            _shown[key].free()
            _shown.erase(key)
    if slot == "face":
        _change_face(next.has("face"))
    for name in needed:
        if not _shown.has(name):
            var item := MeshInstance3D.new()
            item.name = name
            item.mesh = _library[name][0]
            item.skin = _library[name][1]
            _skeleton.add_child(item)
            item.skeleton = item.get_path_to(_skeleton)
            _shown[name] = item
        if name.begins_with("Coverage "):
            _shown[name].material_override = null if next.has("face") else _base[_BODY].get_active_material(0)
    _cover(_BODY, "Coverage Hands" in needed)
    for key in _HIDE:
        for name in _HIDE[key]:
            _cover(name, next.has(key))
    _selected = next
    return true

