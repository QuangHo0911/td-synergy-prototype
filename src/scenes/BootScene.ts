import Phaser from 'phaser';

export const IGNIS_ATLAS_KEY = 'ignis';
export const IGNIS_IDLE_ANIM = 'ignis-idle';
export const IGNIS_ATTACK03_ANIM = 'ignis-attack03';
export const IGNIS_ARROW_FRAME = 'ignis_arrow';

export const PYRA_ATLAS_KEY = 'pyra';
export const PYRA_IDLE_ANIM = 'pyra-idle';
export const PYRA_ATTACK_ANIM = 'pyra-attack';
export const PYRA_PROJECTILE_ANIM = 'pyra-projectile';
export const PYRA_IMPACT_ANIM = 'pyra-impact';

export class BootScene extends Phaser.Scene {
  constructor() {
    super('BootScene');
  }

  public preload(): void {
    const { width, height } = this.scale;
    this.cameras.main.setBackgroundColor('#0f172a');

    const barWidth = 260;
    const barHeight = 14;
    const barX = (width - barWidth) / 2;
    const barY = height / 2;

    const frame = this.add
      .rectangle(width / 2, barY, barWidth + 4, barHeight + 4, 0x1e293b)
      .setStrokeStyle(1.5, 0x475569);
    const fill = this.add.rectangle(barX, barY, 0, barHeight, 0xef4444).setOrigin(0, 0.5);
    const label = this.add
      .text(width / 2, barY - 24, 'Đang tải tài nguyên...', {
        fontSize: '13px',
        color: '#cbd5e1',
      })
      .setOrigin(0.5);

    this.load.on('progress', (value: number) => {
      fill.width = barWidth * value;
    });

    this.load.once('complete', () => {
      frame.destroy();
      fill.destroy();
      label.destroy();
    });

    this.load.atlas(
      IGNIS_ATLAS_KEY,
      'assets/atlases/ignis-test.png',
      'assets/atlases/ignis-test.json',
    );
    this.load.atlas(
      PYRA_ATLAS_KEY,
      'assets/atlases/pyra.png',
      'assets/atlases/pyra.json',
    );
  }

  public create(): void {
    // Keep pixel-art hero sprites crisp while main game canvas retains antialiasing for vector shapes
    for (const key of [IGNIS_ATLAS_KEY, PYRA_ATLAS_KEY]) {
      const tex = this.textures.get(key);
      if (tex) {
        tex.setFilter(Phaser.Textures.FilterMode.NEAREST);
      }
    }

    if (!this.anims.exists(IGNIS_IDLE_ANIM)) {
      this.anims.create({
        key: IGNIS_IDLE_ANIM,
        frames: Array.from({ length: 6 }, (_, i) => ({
          key: IGNIS_ATLAS_KEY,
          frame: `ignis_idle_${i}`,
        })),
        frameRate: 10,
        repeat: -1,
      });
    }

    if (!this.anims.exists(IGNIS_ATTACK03_ANIM)) {
      this.anims.create({
        key: IGNIS_ATTACK03_ANIM,
        frames: Array.from({ length: 9 }, (_, i) => ({
          key: IGNIS_ATLAS_KEY,
          frame: `ignis_attack03_${i}`,
        })),
        frameRate: 10,
        repeat: 0,
      });
    }

    if (!this.anims.exists(PYRA_IDLE_ANIM)) {
      this.anims.create({
        key: PYRA_IDLE_ANIM,
        frames: Array.from({ length: 6 }, (_, i) => ({
          key: PYRA_ATLAS_KEY,
          frame: `pyra_idle_${i}`,
        })),
        frameRate: 10,
        repeat: -1,
      });
    }

    if (!this.anims.exists(PYRA_ATTACK_ANIM)) {
      this.anims.create({
        key: PYRA_ATTACK_ANIM,
        frames: Array.from({ length: 6 }, (_, i) => ({
          key: PYRA_ATLAS_KEY,
          frame: `pyra_attack_${i}`,
        })),
        frameRate: 10,
        repeat: 0,
      });
    }

    if (!this.anims.exists(PYRA_PROJECTILE_ANIM)) {
      this.anims.create({
        key: PYRA_PROJECTILE_ANIM,
        frames: Array.from({ length: 4 }, (_, i) => ({
          key: PYRA_ATLAS_KEY,
          frame: `pyra_projectile_${i}`,
        })),
        frameRate: 12,
        repeat: -1,
      });
    }

    if (!this.anims.exists(PYRA_IMPACT_ANIM)) {
      this.anims.create({
        key: PYRA_IMPACT_ANIM,
        frames: Array.from({ length: 5 }, (_, i) => ({
          key: PYRA_ATLAS_KEY,
          frame: `pyra_impact_${i}`,
        })),
        frameRate: 13,
        repeat: 0,
      });
    }

    this.scene.start('GameScene');
  }
}
