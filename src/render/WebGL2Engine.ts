import * as THREE from 'three';

export interface WebGL2EngineOptions {
  container: HTMLElement;
  backgroundColor?: number;
  maxPixelRatio?: number;
  onContextLost?: () => void;
  onContextRestored?: () => void;
}

/**
 * Three.js WebGL2 renderer wrapper implementing knowledge/threejs-webgl2-ts-coding:
 * - Explicit WebGL2RenderingContext with alpha: false (opaque canvas compositing)
 * - rAF-coalesced, dirty-checked resize (prevents macOS GPU stalls during live window drag)
 * - webglcontextlost / webglcontextrestored lifecycle handling
 * - Explicit GPU resource disposal (never relying on JS GC)
 */
export class WebGL2Engine {
  public readonly canvas: HTMLCanvasElement;
  public readonly renderer: THREE.WebGLRenderer;
  public readonly scene: THREE.Scene;
  private readonly container: HTMLElement;
  private readonly maxPixelRatio: number;
  private readonly resizeObserver: ResizeObserver;
  private readonly handleContextLost: (event: Event) => void;
  private readonly handleContextRestored: () => void;
  private contextLost = false;

  private attachedCamera: THREE.PerspectiveCamera | null = null;
  private onResizedCallback: ((width: number, height: number) => void) | null = null;
  private needsResize = true;
  private lastWidth = 0;
  private lastHeight = 0;
  private lastDpr = 0;

  constructor(options: WebGL2EngineOptions) {
    this.container = options.container;
    this.maxPixelRatio = Math.min(options.maxPixelRatio ?? 1.5, 1.5);

    this.canvas = document.createElement('canvas');
    this.canvas.style.position = 'absolute';
    this.canvas.style.inset = '0';
    this.canvas.style.display = 'block';
    this.canvas.style.width = '100%';
    this.canvas.style.height = '100%';
    this.container.replaceChildren(this.canvas);

    const gl = this.canvas.getContext('webgl2', {
      alpha: false,
      antialias: true,
      powerPreference: 'high-performance',
    });
    if (!gl) {
      throw new Error('WebGL2RenderingContext is required but not supported in this browser.');
    }

    this.renderer = new THREE.WebGLRenderer({
      canvas: this.canvas,
      context: gl,
      alpha: false,
      antialias: true,
    });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, this.maxPixelRatio));
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFShadowMap;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.08;

    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(options.backgroundColor ?? 0x0f172a);

    this.handleContextLost = (event: Event): void => {
      event.preventDefault();
      this.contextLost = true;
      options.onContextLost?.();
    };
    this.handleContextRestored = (): void => {
      this.contextLost = false;
      this.needsResize = true;
      this.lastWidth = 0;
      this.lastHeight = 0;
      options.onContextRestored?.();
    };
    this.canvas.addEventListener('webglcontextlost', this.handleContextLost, false);
    this.canvas.addEventListener('webglcontextrestored', this.handleContextRestored, false);

    // Only mark dirty inside ResizeObserver; perform actual WebGL2 backbuffer resize once per rAF
    this.resizeObserver = new ResizeObserver(() => {
      this.needsResize = true;
    });
    this.resizeObserver.observe(this.container);
    this.syncSizeIfNeeded();
  }

  public attachCamera(
    camera: THREE.PerspectiveCamera,
    onResized?: (width: number, height: number) => void,
  ): void {
    this.attachedCamera = camera;
    this.onResizedCallback = onResized ?? null;
    this.needsResize = true;
    this.syncSizeIfNeeded();
  }

  public isContextLost(): boolean {
    return this.contextLost;
  }

  public syncSizeIfNeeded(cameraOverride?: THREE.PerspectiveCamera): void {
    const dpr = Math.min(window.devicePixelRatio || 1, this.maxPixelRatio);
    const width = Math.floor(this.container.clientWidth);
    const height = Math.floor(this.container.clientHeight);
    if (width < 1 || height < 1) return;

    const changed =
      this.needsResize ||
      width !== this.lastWidth ||
      height !== this.lastHeight ||
      dpr !== this.lastDpr;

    if (!changed) return;

    this.needsResize = false;
    this.lastWidth = width;
    this.lastHeight = height;
    this.lastDpr = dpr;

    this.renderer.setPixelRatio(dpr);
    this.renderer.setSize(width, height, false);

    const cam = cameraOverride ?? this.attachedCamera;
    if (cam) {
      cam.aspect = width / height;
      cam.updateProjectionMatrix();
    }
    this.onResizedCallback?.(width, height);
  }

  public resize(camera?: THREE.PerspectiveCamera): void {
    this.needsResize = true;
    this.syncSizeIfNeeded(camera);
  }

  public render(camera: THREE.Camera): void {
    if (this.contextLost) return;
    if (camera instanceof THREE.PerspectiveCamera) {
      this.syncSizeIfNeeded(camera);
    } else {
      this.syncSizeIfNeeded();
    }
    this.renderer.render(this.scene, camera);
  }

  public static disposeObject3D(root: THREE.Object3D): void {
    const geometries = new Set<THREE.BufferGeometry>();
    const materials = new Set<THREE.Material>();
    const textures = new Set<THREE.Texture>();

    root.traverse((node) => {
      if (
        node instanceof THREE.Mesh ||
        node instanceof THREE.InstancedMesh ||
        node instanceof THREE.Line
      ) {
        geometries.add(node.geometry);
        const mats = Array.isArray(node.material) ? node.material : [node.material];
        for (const mat of mats) {
          materials.add(mat);
          for (const value of Object.values(mat)) {
            if (value instanceof THREE.Texture) {
              textures.add(value);
            }
          }
        }
      }
    });

    for (const tex of textures) tex.dispose();
    for (const mat of materials) mat.dispose();
    for (const geo of geometries) geo.dispose();
  }

  public dispose(): void {
    this.renderer.setAnimationLoop(null);
    this.resizeObserver.disconnect();
    this.canvas.removeEventListener('webglcontextlost', this.handleContextLost);
    this.canvas.removeEventListener('webglcontextrestored', this.handleContextRestored);
    WebGL2Engine.disposeObject3D(this.scene);
    this.renderer.dispose();
  }
}
