extends SceneTree
func _initialize():
    run.call_deferred()
func run():
    check_variant("res://Merchant Coin Balance.glb", true)
    check_variant("res://Merchant Coin Balance (Brass).glb", false)
    quit()
func check_variant(path, gold):
    print(path)
    var scale = load(path).instantiate()
    root.add_child(scale)
    var beam = scale.get_node("Balance beam")
    var left = beam.get_node("Left empty pan and chains")
    var right = beam.get_node("Right empty pan and chains")
    var gems=beam.get_node_or_null("Hex-cut ruby inlays")
    assert((gems!=null)==gold)
    if gold:
        var red=false
        for i in range(gems.mesh.get_surface_count()):
            var mat=gems.mesh.surface_get_material(i)
            if mat.resource_name.begins_with("Ruby"):
                assert(mat.vertex_color_use_as_albedo)
                var colors=gems.mesh.surface_get_arrays(i)[Mesh.ARRAY_COLOR]
                assert(colors.size()>0 && colors[0].r>colors[0].g)
                red=true
        assert(red)
    var animator = scale.get_node("AnimationPlayer")
    print("Clips ",animator.get_animation_list())
    var bottom = 1.0
    var count = 0
    for title in ["Center","Left","Right","Center","Right","Left","Center"]:
        assert(animator.has_animation(title))
        animator.play(title,0.35)
        for i in range(72):
            animator.advance(1.0/60.0)
            if gold:
                assert(gems.global_transform.is_equal_approx(beam.global_transform))
            for pan in [left,right]:
                assert(pan.global_basis.is_equal_approx(Basis.IDENTITY))
                var z = pan.global_position.y + pan.mesh.get_aabb().position.y
                assert(z>.033)
                bottom=min(bottom,z)
            count+=1
        print(title, " beam ",beam.rotation_degrees.z," heights ", left.position.y, " ", left.global_position.y," ",right.global_position.y)
        assert(abs(beam.rotation_degrees.z-{"Center":0,"Left":12,"Right":-12}[title])<.01)
    print("PASS samples ",count," minimum ",bottom)
    scale.free()
