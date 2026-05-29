export async function slide06(presentation, ctx) {
  const slide = presentation.slides.add();
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-06-bg.png", x: 0, y: 0, width: 1280, height: 720, fit: "contain", alt: "slide 06 png layer 1", name: "s06-slide-06-bg" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-06-title.png", x: 0, y: 0, width: 900, height: 150, fit: "contain", alt: "slide 06 png layer 2", name: "s06-slide-06-title" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-06-form.png", x: 88, y: 172, width: 430, height: 440, fit: "contain", alt: "slide 06 png layer 3", name: "s06-slide-06-form" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-06-types.png", x: 594, y: 174, width: 610, height: 206, fit: "contain", alt: "slide 06 png layer 4", name: "s06-slide-06-types" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-06-preview.png", x: 594, y: 404, width: 610, height: 220, fit: "contain", alt: "slide 06 png layer 5", name: "s06-slide-06-preview" });
  return slide;
}
