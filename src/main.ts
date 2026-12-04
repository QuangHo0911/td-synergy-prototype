import './style.css';
import { EventBus } from './core/EventBus';
import { GameState } from './core/GameState';
import { ALL_MAPS, getMapByNumber } from './data/maps/maps.data';
import { VoxelStage } from './render/VoxelStage';
import { SaveSystem } from './systems/SaveSystem';
import { HudController } from './ui/HudController';

const events = new EventBus();
const saveSystem = new SaveSystem();
const initialMap = getMapByNumber(saveSystem.getSnapshot().unlockedMap) ?? ALL_MAPS[0];
const gameState = new GameState(initialMap, events, Math.random, saveSystem);

// Mount Hybrid HTML/CSS HUD (with 10-Map Select & 1-3★ Persistence)
new HudController(gameState);

// Mount Three.js WebGL2 3D Voxel Stage
const rootEl = document.getElementById('three-root');
if (!rootEl) {
  throw new Error('Missing #three-root container element in index.html');
}

const stage = new VoxelStage(rootEl, gameState);

window.addEventListener('beforeunload', () => {
  stage.dispose();
});
