// Appended only in the offline review tool. The original vertex, caster
// and skin programs, joint palette, depth and multisample state are shared.
#undef avatarSurface
fragment Tint avatarSurface(Surface in [[stage_in]], constant View& cam [[buffer(1)]]){
#if defined(ALBEDO)
    // No glints, occlusion, sheen, incident illumination or tone mapping.
    float3 rgb=float3(in.base);
#elif defined(NORMALS)
    float3 n=normalize(float3(in.normal));
    // Show unflipped vertex normals in camera space, before fabric shading.
    float3 rgb=.5f+.5f*float3(dot(n,cam.right.xyz),dot(n,cam.up.xyz),-dot(n,cam.forward.xyz));
#elif defined(REGIONS)
    // No lighting. Separate the inset iris from the white of the eye, and
    // the sculpted, tinted mouth interior from the surrounding skin.
    bool iris=in.kind==Iris && in.detail.z>.5h;
    bool lip=in.kind==Skin && in.base.g<.31h && in.base.b<.28h;
    float3 rgb=float3(float(in.kind+1)/16.f,iris?1.f:0.f,lip?1.f:0.f);
#else
    float3 n=normalize(float3(in.normal));
    // Linear, untextured diffuse response. Keep the low side light to
    // expose flat spots on the cheek, the locks and the shoulder seam.
    float3 l=normalize(-.82f*cam.right.xyz+.87f*cam.up.xyz-.76f*cam.forward.xyz);
    float3 r=normalize(.86f*cam.right.xyz+.22f*cam.up.xyz-.45f*cam.forward.xyz);
    float3 b=normalize(.34f*cam.right.xyz+.60f*cam.up.xyz+.74f*cam.forward.xyz);
    float v=.098f+.34f*saturate(dot(l,n))+.094f*saturate(dot(r,n))+.175f*saturate(dot(b,n));
    float3 rgb=float3(v);
#endif
    return {half4(half3(rgb),1.h),deforming,coverage(in.alpha,in.position.xy)};
}
