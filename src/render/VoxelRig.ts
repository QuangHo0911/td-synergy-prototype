import * as THREE from 'three';
import type { ClassId, StarLevel } from '../core/types';

export type VoxelJointName =
  | 'root'
  | 'pelvis'
  | 'torso'
  | 'head'
  | 'leftArm'
  | 'rightArm'
  | 'weapon'
  | 'leftLeg'
  | 'rightLeg';

export type StarFormName = 'base' | 'veteran' | 'ascended';

export interface VoxelRigPalette {
  primary: number;
  secondary: number;
  accent: number;
  skin?: number;
}

export interface VoxelRigOptions {
  star?: StarLevel;
  heroClass?: ClassId;
}

/**
 * Hierarchical Object3D Voxel Rig.
 * - Uses Three.js parent-child world matrix propagation for limb/weapon animation.
 * - Enforces constant unit scale (1.0x) across 1★, 2★, and 3★ (NO star-tier size inflation).
 * - Differentiates star tiers purely through distinct 3D Voxel silhouettes, armor/headgear,
 *   back-crests/capes, class-specific weapon evolutions, and emissive trim.
 */
export class VoxelRig {
  public readonly root = new THREE.Group();
  public readonly joints: Record<VoxelJointName, THREE.Object3D>;
  public readonly star: StarLevel;
  public readonly formName: StarFormName;
  public readonly heroClass: ClassId;

  constructor(palette: VoxelRigPalette, options: VoxelRigOptions = {}) {
    this.star = options.star ?? 1;
    this.formName = this.star === 3 ? 'ascended' : this.star === 2 ? 'veteran' : 'base';
    this.heroClass = options.heroClass ?? 'marksman';

    const skinColor = palette.skin ?? 0xfde68a;

    const pelvis = new THREE.Group();
    pelvis.position.set(0, 0.55, 0);

    const torso = new THREE.Group();
    torso.position.set(0, 0.35, 0);

    const head = new THREE.Group();
    head.position.set(0, 0.52, 0);

    const leftArm = new THREE.Group();
    leftArm.position.set(-0.42, 0.32, 0);

    const rightArm = new THREE.Group();
    rightArm.position.set(0.42, 0.32, 0);

    const weapon = new THREE.Group();
    weapon.position.set(0, -0.35, 0.28);

    const leftLeg = new THREE.Group();
    leftLeg.position.set(-0.18, 0, 0);

    const rightLeg = new THREE.Group();
    rightLeg.position.set(0.18, 0, 0);

    const matPrimary = new THREE.MeshStandardMaterial({
      color: palette.primary,
      roughness: this.star === 3 ? 0.52 : 0.72,
      metalness: this.star === 3 ? 0.25 : 0.1,
    });
    const matSecondary = new THREE.MeshStandardMaterial({
      color: palette.secondary,
      roughness: 0.78,
      metalness: this.star >= 2 ? 0.2 : 0.05,
    });
    const matAccent = new THREE.MeshStandardMaterial({
      color: palette.accent,
      emissive: palette.accent,
      emissiveIntensity: this.star === 3 ? 0.85 : this.star === 2 ? 0.5 : 0.3,
      roughness: 0.35,
      metalness: 0.25,
    });
    const matSkin = new THREE.MeshStandardMaterial({
      color: skinColor,
      roughness: 0.85,
    });
    const matSilver = new THREE.MeshStandardMaterial({
      color: 0xe2e8f0,
      roughness: 0.35,
      metalness: 0.65,
    });
    const matGold = new THREE.MeshStandardMaterial({
      color: 0xfacc15,
      emissive: 0xca8a04,
      emissiveIntensity: 0.4,
      roughness: 0.28,
      metalness: 0.75,
    });

    const addBox = (
      parent: THREE.Object3D,
      size: [number, number, number],
      offset: [number, number, number],
      mat: THREE.Material,
      rot?: [number, number, number],
    ): THREE.Mesh => {
      const mesh = new THREE.Mesh(new THREE.BoxGeometry(size[0], size[1], size[2]), mat);
      mesh.position.set(offset[0], offset[1], offset[2]);
      if (rot) mesh.rotation.set(rot[0], rot[1], rot[2]);
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      parent.add(mesh);
      return mesh;
    };

    // === 1. CONSTANT-SIZE CORE BODY (Identical footprint & height across 1★/2★/3★) ===
    addBox(torso, [0.6, 0.66, 0.4], [0, 0, 0], matPrimary);
    addBox(head, [0.54, 0.54, 0.54], [0, 0.24, 0], matSkin);
    addBox(leftArm, [0.22, 0.5, 0.22], [0, -0.2, 0], matSecondary);
    addBox(rightArm, [0.22, 0.5, 0.22], [0, -0.2, 0], matSecondary);
    addBox(leftLeg, [0.24, 0.52, 0.24], [0, -0.26, 0], matSecondary);
    addBox(rightLeg, [0.24, 0.52, 0.24], [0, -0.26, 0], matSecondary);

    // === 2. STAR-TIER DISTINCT SILHOUETTE & ARMOR EVOLUTION (Same 1.0x Size!) ===
    if (this.star === 1) {
      // 1★ Base Form: Minimalist recruit cap & simple waist belt
      addBox(head, [0.58, 0.14, 0.58], [0, 0.54, 0], matPrimary);
      addBox(torso, [0.64, 0.1, 0.44], [0, -0.22, 0], matSecondary);
    } else if (this.star === 2) {
      // 2★ Veteran Form: Crested helm, shoulder pauldrons, chest plate, back cape & silver base ring
      addBox(head, [0.6, 0.18, 0.6], [0, 0.54, 0], matPrimary);
      addBox(head, [0.14, 0.16, 0.56], [0, 0.68, -0.02], matSilver); // helm crest
      addBox(head, [0.58, 0.1, 0.12], [0, 0.42, 0.26], matSilver); // brow visor

      // Reinforced chest plate & pauldrons
      addBox(torso, [0.44, 0.34, 0.08], [0, 0.06, 0.22], matSilver);
      addBox(leftArm, [0.3, 0.18, 0.3], [-0.03, 0.06, 0], matSilver);
      addBox(rightArm, [0.3, 0.18, 0.3], [0.03, 0.06, 0], matSilver);

      // Back cape
      addBox(torso, [0.52, 0.62, 0.08], [0, -0.1, -0.24], matSecondary, [0.18, 0, 0]);

      // Subtle silver/blue rank ring at ground level (does not change body size)
      const ring = new THREE.Mesh(
        new THREE.RingGeometry(0.42, 0.5, 20),
        new THREE.MeshBasicMaterial({
          color: 0x93c5fd,
          side: THREE.DoubleSide,
          transparent: true,
          opacity: 0.72,
        }),
      );
      ring.rotation.x = -Math.PI / 2;
      ring.position.y = 0.02;
      this.root.add(ring);
    } else {
      // 3★ Ascended Form: Elemental crown/horns, glowing visor, gilded armor, back wings & gold rune ring
      addBox(head, [0.6, 0.16, 0.6], [0, 0.54, 0], matGold);
      addBox(head, [0.12, 0.22, 0.12], [-0.24, 0.7, 0.06], matAccent, [0, 0, 0.22]); // left horn/crown spire
      addBox(head, [0.12, 0.22, 0.12], [0.24, 0.7, 0.06], matAccent, [0, 0, -0.22]); // right horn/crown spire
      addBox(head, [0.14, 0.24, 0.14], [0, 0.72, 0.12], matGold); // central crown gem
      addBox(head, [0.42, 0.1, 0.06], [0, 0.28, 0.27], matAccent); // glowing visor eyes

      // Gilded chest emblem & winged pauldrons
      addBox(torso, [0.46, 0.38, 0.1], [0, 0.06, 0.23], matGold);
      addBox(torso, [0.18, 0.18, 0.06], [0, 0.08, 0.28], matAccent);
      addBox(leftArm, [0.34, 0.22, 0.34], [-0.04, 0.08, 0], matGold);
      addBox(rightArm, [0.34, 0.22, 0.34], [0.04, 0.08, 0], matGold);

      // Sculpted voxel elemental back-wings / mantle crest (iconic 3★ silhouette!)
      addBox(torso, [0.16, 0.56, 0.1], [-0.38, 0.14, -0.26], matAccent, [0.15, -0.25, 0.42]);
      addBox(torso, [0.16, 0.56, 0.1], [0.38, 0.14, -0.26], matAccent, [0.15, 0.25, -0.42]);
      addBox(torso, [0.28, 0.64, 0.08], [0, -0.06, -0.25], matGold, [0.14, 0, 0]);

      // Golden rune ring at ground level (still strictly 1.0x unit scale!)
      const ring = new THREE.Mesh(
        new THREE.RingGeometry(0.45, 0.54, 6),
        new THREE.MeshBasicMaterial({
          color: 0xfacc15,
          side: THREE.DoubleSide,
          transparent: true,
          opacity: 0.85,
        }),
      );
      ring.rotation.x = -Math.PI / 2;
      ring.position.y = 0.025;
      this.root.add(ring);
    }

    // === 3. CLASS-SPECIFIC WEAPON EVOLUTION BY STAR TIER ===
    const trimMat = this.star === 3 ? matGold : this.star === 2 ? matSilver : matSecondary;
    if (this.heroClass === 'marksman') {
      // Bow / Crossbow / Rail Rifle evolution
      addBox(weapon, [0.12, 0.12, 0.72], [0, 0, 0.2], matAccent);
      if (this.star >= 2) {
        addBox(weapon, [0.56, 0.08, 0.1], [0, 0, 0.36], trimMat); // crossbow limb
      }
      if (this.star === 3) {
        addBox(weapon, [0.7, 0.1, 0.1], [0, 0.04, 0.44], matAccent); // energy twin-arc
      }
    } else if (this.heroClass === 'mage') {
      // Staff + floating elemental crystal evolution
      addBox(weapon, [0.11, 0.96, 0.11], [0, 0.26, 0.18], trimMat);
      addBox(weapon, [0.22, 0.22, 0.22], [0, 0.78, 0.18], matAccent);
      if (this.star >= 2) {
        addBox(weapon, [0.34, 0.08, 0.34], [0, 0.64, 0.18], trimMat); // staff collar
      }
      if (this.star === 3) {
        addBox(weapon, [0.3, 0.3, 0.3], [0, 0.82, 0.18], matAccent, [0.78, 0.78, 0]); // rotated mythic crystal
      }
    } else if (this.heroClass === 'artillery') {
      // Heavy voxel cannon evolution
      addBox(weapon, [0.24, 0.24, 0.76], [0, 0.04, 0.22], matSecondary);
      addBox(weapon, [0.28, 0.28, 0.12], [0, 0.04, 0.56], matAccent);
      if (this.star >= 2) {
        addBox(weapon, [0.3, 0.1, 0.56], [0, 0.18, 0.26], trimMat); // reinforced top rail
      }
      if (this.star === 3) {
        addBox(weapon, [0.14, 0.14, 0.72], [0.16, 0.04, 0.24], matGold); // twin-linked heavy barrel
      }
    } else {
      // Warden: Right-hand mace/blade + Left-hand tower shield evolution
      addBox(weapon, [0.14, 0.14, 0.64], [0, 0, 0.2], trimMat);
      addBox(weapon, [0.24, 0.24, 0.24], [0, 0, 0.48], matAccent);
      // Left-arm shield
      const shieldW = this.star === 3 ? 0.14 : 0.1;
      const shieldH = this.star >= 2 ? 0.58 : 0.46;
      addBox(leftArm, [shieldW, shieldH, 0.44], [-0.16, -0.18, 0.12], this.star === 3 ? matGold : matPrimary);
      if (this.star >= 2) {
        addBox(leftArm, [0.06, 0.24, 0.24], [-0.22, -0.18, 0.12], matAccent); // glowing shield boss
      }
    }

    // Wire hierarchy
    rightArm.add(weapon);
    torso.add(head, leftArm, rightArm);
    pelvis.add(torso, leftLeg, rightLeg);
    this.root.add(pelvis);

    // Strictly lock constant unit size (1.0x) regardless of star tier
    this.root.scale.set(1, 1, 1);

    this.joints = {
      root: this.root,
      pelvis,
      torso,
      head,
      leftArm,
      rightArm,
      weapon,
      leftLeg,
      rightLeg,
    };
  }

  public setUniformScale(scale: number): void {
    this.root.scale.set(scale, scale, scale);
  }

  public lookAtWorld(target: THREE.Vector3): void {
    this.root.lookAt(target.x, this.root.position.y, target.z);
  }
}
