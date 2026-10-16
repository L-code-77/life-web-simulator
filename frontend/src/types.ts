export interface Talent {
    id: string; name: string; icon: string; desc: string; rarity?: string;
}

export interface EventChoice {
    text: string;
    effects: Record<string, number>;
    _actual_effects?: Record<string, number>;
}

export interface GameEvent {
    id: string; title: string; desc: string;
    choices: EventChoice[];
    min_age: number; max_age: number;
    tags: string[]; weight: number;
    system?: string;
}

export interface Player {
    [key: string]: any;
    年龄: number; 存活: boolean; 回合: number;
    体力: number; 智力: number; 魅力: number;
    财富: number; 快乐: number; 健康: number;
    道德: number; 意志力: number; 运气: number;
    学识: number; 职业声望: number; 人脉: number;
    天赋: Talent[];
    事件记录: any[];
    选择记录: any[];
    已解锁成就: string[];
    有配偶: boolean; 有孩子: boolean;
    创业次数: number; 旅行次数: number;
    name: string;
    当前职业路径?: string;
    main_system?: string;
    hidden_systems?: Record<string, any>;
    学历?: number;
}

export interface Ending {
    id: string; name: string; icon: string;
    desc: string; score: number; category?: string;
}

export interface GameState {
    player: Player | null;
    evt: GameEvent | null;
    ending: Ending | null;
    log: any[];
    page: string;
    name: string;
}
