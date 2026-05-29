export async function slide07(presentation, ctx) {
  const slide = presentation.slides.add();
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-07-bg.png", x: 0, y: 0, width: 1280, height: 720, fit: "contain", alt: "slide 07 png layer 1", name: "s07-slide-07-bg" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-07-title.png", x: 0, y: 0, width: 880, height: 150, fit: "contain", alt: "slide 07 png layer 2", name: "s07-slide-07-title" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-07-list.png", x: 72, y: 176, width: 310, height: 420, fit: "contain", alt: "slide 07 png layer 3", name: "s07-slide-07-list" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-07-editor.png", x: 410, y: 176, width: 480, height: 420, fit: "contain", alt: "slide 07 png layer 4", name: "s07-slide-07-editor" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-07-code.png", x: 926, y: 176, width: 300, height: 420, fit: "contain", alt: "slide 07 png layer 5", name: "s07-slide-07-code" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-07-footer.png", x: 200, y: 632, width: 880, height: 70, fit: "contain", alt: "slide 07 png layer 6", name: "s07-slide-07-footer" });
  return slide;
}
