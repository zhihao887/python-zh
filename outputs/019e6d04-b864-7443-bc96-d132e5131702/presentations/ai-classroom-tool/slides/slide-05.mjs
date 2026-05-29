export async function slide05(presentation, ctx) {
  const slide = presentation.slides.add();
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-05-bg.png", x: 0, y: 0, width: 1280, height: 720, fit: "contain", alt: "slide 05 png layer 1", name: "s05-slide-05-bg" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-05-title.png", x: 0, y: 0, width: 920, height: 150, fit: "contain", alt: "slide 05 png layer 2", name: "s05-slide-05-title" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-05-errors.png", x: 78, y: 174, width: 520, height: 430, fit: "contain", alt: "slide 05 png layer 3", name: "s05-slide-05-errors" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-05-suggestions.png", x: 642, y: 174, width: 560, height: 430, fit: "contain", alt: "slide 05 png layer 4", name: "s05-slide-05-suggestions" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-05-footer.png", x: 204, y: 632, width: 870, height: 66, fit: "contain", alt: "slide 05 png layer 5", name: "s05-slide-05-footer" });
  return slide;
}
