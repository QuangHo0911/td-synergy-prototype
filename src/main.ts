import Phaser from 'phaser';
import './style.css';
import { EventBus } from './core/EventBus';
import { GameState } from './core/GameState';
import { MAP_1 } from './data/maps/map1.data';
import { BootScene } from './scenes/BootScene';
import { GameScene } from './scenes/GameScene';
import { HudController } from './ui/HudController';

const events = new EventBus();
const gameState = new GameState(MAP_1, events);

// Mount Hybrid HTML/CSS HUD
new HudController(gameState);

// Mount Phaser 4 Canvas Scenes (BootScene preloads atlases before starting GameScene)
const bootScene = new BootScene();
const gameScene = new GameScene();
gameScene.bindGameState(gameState);

const config: Phaser.Types.Core.GameConfig = {
  type: Phaser.AUTO,
  parent: 'phaser-root',
  width: MAP_1.width,
  height: MAP_1.height,
  backgroundColor: '#0f172a',
  antialias: true,
  scale: {
    mode: Phaser.Scale.FIT,
    autoCenter: Phaser.Scale.CENTER_BOTH,
  },
  scene: [bootScene, gameScene],
};

new Phaser.Game(config);
