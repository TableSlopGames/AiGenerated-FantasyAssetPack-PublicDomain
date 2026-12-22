@tool
extends AnimationPlayer
## A single AnimationPlayer timeline controls orientation, contacts and completion.
## The wrapper origin is the table surface. Only the imported model moves.

@export_storage var _display_path: NodePath
@export_storage var _radius: float
@export_storage var _edge_radius: float
@export_storage var _corners: PackedVector3Array

const _FIRST := 0.56
const _SECOND := 0.85
const _THIRD := 1.015
const _END := 1.15

var _die: Node3D
var _random := RandomNumberGenerator.new()
var _clip: StringName
var _from := Quaternion.IDENTITY
var _to := Quaternion.IDENTITY
var _axis := Vector3.RIGHT
var _turns := 3
var _heights := PackedFloat32Array()
var _lift := 1.0

# This property is keyed by the named clips, including during seeks and speed changes.
var _phase := 0.0:
    set(value):
        # Godot rewinds a finished clip before emitting animation_started on replay.
        # Preserve the previous landing until the next launch has captured it.
        if value == 0.0 and not is_playing() and not Engine.is_editor_hint():
            return
        _phase = value
        if not is_instance_valid(_die):
            return
        if _clip != assigned_animation or _heights.is_empty():
            _prepare(assigned_animation)
        if not _heights.is_empty():
            _sample(clampf(value, 0.0, 1.0) * _END)


func _ready() -> void:
    _die = get_node(_display_path) as Node3D
    _random.randomize()
    if not animation_started.is_connected(_prepare):
        animation_started.connect(_prepare)


func _prepare(key: StringName) -> void:
    if not is_instance_valid(_die) or key == &"" or not has_animation(key):
        return
    # play() after pause() emits animation_started again at the paused position.
    if key == _clip and not _heights.is_empty() and current_animation_position > 0.0:
        return
    var clip := get_animation(key)
    if not clip.has_meta(&"_landing"):
        _heights.clear()
        return
    _clip = key
    var target: Basis = clip.get_meta(&"_landing")
    _from = _die.quaternion.normalized()
    var yaw := 0.0
    var heading := 0.6
    if Engine.is_editor_hint():
        # Scrubbing the same clip in the editor should reproduce the same pose.
        _from = Quaternion.IDENTITY
        _heights = PackedFloat32Array([_radius])
    else:
        yaw = _random.randf_range(-0.27, 0.27)
        heading = _random.randf_range(0.0, TAU)
        _turns = _random.randi_range(2, 3)
        _lift = _random.randf_range(0.91, 1.09)
        _heights = PackedFloat32Array([_die.position.y])
    _axis = Vector3(cos(heading), 0.0, sin(heading))
    _to = (Quaternion(Vector3.UP, yaw) * target.orthonormalized().get_rotation_quaternion()).normalized()
    for impact in [_FIRST, _SECOND, _THIRD]:
        _heights.append(_support(_orientation(impact)))


func _orientation(t: float) -> Quaternion:
    if t >= _END - 0.00001:
        return _to
    var remaining: float
    if t < _FIRST:
        # Whole revolutions preserve the old pose at launch, even on a repeated roll.
        var u := t / _FIRST
        remaining = lerpf(TAU * _turns, 3.25, u)
        return (Quaternion(_axis, -remaining) * _from.slerp(_to, smoothstep(0.0, 1.0, u))).normalized()
    if t < _SECOND:
        remaining = lerpf(3.25, 0.62, (t - _FIRST) / (_SECOND - _FIRST))
    elif t < _THIRD:
        remaining = lerpf(0.62, -0.115, (t - _SECOND) / (_THIRD - _SECOND))
    else:
        var u := (t - _THIRD) / (_END - _THIRD)
        remaining = -0.115 * cos(u * PI * 1.5) * (1.0 - u) * (1.0 - u)
    return Quaternion(_axis, -remaining) * _to


func _support(q: Quaternion) -> float:
    # The rounded hull is the inset solid expanded by the bevel radius.
    var down := q.inverse() * Vector3.DOWN
    var lowest := 0.0
    for point in _corners:
        lowest = maxf(lowest, point.dot(down))
    return lowest + _edge_radius


func _arc(u: float, index: int, height: float) -> float:
    return lerpf(_heights[index], _heights[index + 1], u) + 4.0 * u * (1.0 - u) * height


func _sample(t: float) -> void:
    if t >= _END - 0.00001:
        _die.quaternion = _to
        _die.position.y = _radius
        return
    var q := _orientation(t)
    var height := 0.0
    if t < _FIRST:
        height = _arc(t / _FIRST, 0, 5.3 * _radius * _lift)
    elif t < _SECOND:
        height = _arc((t - _FIRST) / (_SECOND - _FIRST), 1, 1.42 * _radius * _lift)
    elif t < _THIRD:
        height = _arc((t - _SECOND) / (_THIRD - _SECOND), 2, 0.46 * _radius * _lift)
    _die.quaternion = q
    _die.position.y = maxf(height, _support(q))
