<!-- Updated project branding for senlin-video. -->

# 画面动效参考

动效和其他镜头一起按[当前复刻流程](../SKILL.md)编排。核对时可参考以下资料。

1. `video/rhythm.md`：每个切点和转场的时间、转场类型和时长、每镜关键帧（时间 + 是哪一种：动作开始 / 到位、转折、元素出入、构图变化……）。每个时间后面的 @数字 是原片帧号，按帧号排（工程用同样的帧率），不要按四舍五入的秒数；动画的关键帧就按这里排，中间交给缓动。
2. 每镜关键帧图 `shots/shot_XXX.jpg`。对照 `shots/shot_XXX_strip.jpg` 和 `shots/shot_XXX_elements.jpg`（如有），核对版式、配色、元素位置、入场方式与时机。
3. 声音：`stems/music.wav` 当配乐，或按 `video/sound.md` 的 BPM 和情绪换一首；音效时间点在 `video/sound.md`。
4. 字幕和花字：`packaging/timeline.json`（时间、位置、样式）。

只想重做其中几镜时，说清楚镜头号和时间范围；其余镜头可以原片占位，做好的片段写进 `remake/mine.json`，用 `rea-video remake out/ref` 拼回原时间线（见 `diy.md`）。
