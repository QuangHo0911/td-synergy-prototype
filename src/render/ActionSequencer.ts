import type { VoxelJointName, VoxelRig } from './VoxelRig';

export interface JointPose {
  rotX?: number;
  rotY?: number;
  rotZ?: number;
  posY?: number;
}

export type MoveAction =
  | {
      type: 'pose';
      duration: number;
      poses: Partial<Record<VoxelJointName, JointPose>>;
    }
  | {
      type: 'emit';
      event: string;
    }
  | {
      type: 'wait';
      duration: number;
    };

export interface MoveDefinition {
  id: string;
  loop?: boolean;
  actions: MoveAction[];
}

export type MoveEventHandler = (eventName: string, moveId: string) => void;

/**
 * Executes a Move defined as a sequence of Actions on a VoxelRig.
 * Scales cleanly with deltaTime * gameSpeed (1x / 2x).
 */
export class ActionSequencer {
  private readonly rig: VoxelRig;
  private readonly onEvent?: MoveEventHandler;
  private activeMove: MoveDefinition | null = null;
  private actionIndex = 0;
  private elapsed = 0;

  constructor(rig: VoxelRig, onEvent?: MoveEventHandler) {
    this.rig = rig;
    this.onEvent = onEvent;
  }

  public play(move: MoveDefinition): void {
    this.activeMove = move;
    this.actionIndex = 0;
    this.elapsed = 0;
  }

  public isPlaying(): boolean {
    return this.activeMove !== null;
  }

  public update(deltaSeconds: number, speedMultiplier = 1): void {
    if (!this.activeMove) return;
    let remaining = deltaSeconds * speedMultiplier;

    while (this.activeMove && remaining >= 0) {
      const action = this.activeMove.actions[this.actionIndex];
      if (!action) {
        if (this.activeMove.loop) {
          this.actionIndex = 0;
          this.elapsed = 0;
          continue;
        }
        this.activeMove = null;
        return;
      }

      if (action.type === 'emit') {
        this.onEvent?.(action.event, this.activeMove.id);
        this.actionIndex += 1;
        this.elapsed = 0;
        continue;
      }

      const duration = Math.max(0.001, action.duration);
      const step = Math.min(remaining, duration - this.elapsed);
      this.elapsed += step;
      remaining -= step;

      if (action.type === 'pose') {
        const t = Math.min(1, this.elapsed / duration);
        this.applyPoseBlend(action.poses, t);
      }

      if (this.elapsed >= duration) {
        this.actionIndex += 1;
        this.elapsed = 0;
      } else {
        break;
      }
    }
  }

  private applyPoseBlend(poses: Partial<Record<VoxelJointName, JointPose>>, t: number): void {
    for (const [jointKey, target] of Object.entries(poses) as [VoxelJointName, JointPose][]) {
      const joint = this.rig.joints[jointKey];
      if (!joint || !target) continue;
      if (target.rotX !== undefined) joint.rotation.x += (target.rotX - joint.rotation.x) * t;
      if (target.rotY !== undefined) joint.rotation.y += (target.rotY - joint.rotation.y) * t;
      if (target.rotZ !== undefined) joint.rotation.z += (target.rotZ - joint.rotation.z) * t;
      if (target.posY !== undefined) joint.position.y += (target.posY - joint.position.y) * t;
    }
  }
}

export const BASIC_ATTACK_MOVE: MoveDefinition = {
  id: 'basic_attack',
  actions: [
    {
      type: 'pose',
      duration: 0.14,
      poses: {
        torso: { rotY: -0.35 },
        rightArm: { rotX: -1.1 },
      },
    },
    {
      type: 'pose',
      duration: 0.1,
      poses: {
        torso: { rotY: 0.4 },
        rightArm: { rotX: 0.65 },
      },
    },
    { type: 'emit', event: 'spawn_projectile' },
    {
      type: 'pose',
      duration: 0.18,
      poses: {
        torso: { rotY: 0 },
        rightArm: { rotX: 0 },
      },
    },
  ],
};
