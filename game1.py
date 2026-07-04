import time

def print_pause(text, delay=1.5):
    """打印文字并暂停片刻，以增强文字冒险的叙事节奏"""
    print(text)
    time.sleep(delay)

def start_game():
    print_pause("\n==================================================")
    print_pause("         欢迎来到《迷失森林与黄金徽章》")
    print_pause("==================================================")
    print_pause("你是一名冒险家，传说森林深处的古老石台上藏有一枚失落的黄金徽章。")
    print_pause("现在，你站在森林的入口，眼前有两条小路。")
    
    while True:
        choice = input("\n你要走左边的【幽暗小径】（输入 1），还是右边的【古老石路】（输入 2）？\n请输入你的选择：").strip()
        if choice == "1":
            dark_path()
            break
        elif choice == "2":
            stone_road()
            break
        else:
            print("输入无效，请输入 1 或 2。")

def dark_path():
    print_pause("\n你走上了幽暗小径，周围大雾弥漫，隐约传来阵阵兽吼。")
    print_pause("走着走着，一条湍急的河流挡住了你的去路。河上有一根看起来摇摇欲坠的独木桥。")
    
    while True:
        choice = input("\n你是要【尝试从独木桥走过去】（输入 1），还是【沿着河边寻找其他过河点】（输入 2）？\n请输入你的选择：").strip()
        if choice == "1":
            print_pause("\n你小心翼翼地踩上独木桥。")
            print_pause("不幸的是，木头早已腐烂，“咔嚓”一声，桥断了！")
            game_over("你掉入湍急的河水中被冲走了。")
            break
        elif choice == "2":
            print_pause("\n你沿着河边走了一会儿，幸运地发现了一艘废弃的小木船和旧木桨。")
            print_pause("你乘坐小船安全地渡过了河，并来到了森林的核心区域。")
            core_area(has_shield=False)
            break
        else:
            print("输入无效，请输入 1 或 2。")

def stone_road():
    print_pause("\n你走上了古老石路。一路上两旁耸立着奇怪的骑士石雕。")
    print_pause("你注意到其中一尊石雕的手中握着一面斑驳的【铁制圆盾】。")
    
    has_shield = False
    while True:
        choice = input("\n你要【拿走这面盾牌】（输入 1），还是【继续前进不节外生枝】（输入 2）？\n请输入你的选择：").strip()
        if choice == "1":
            print_pause("\n你费力地取下了盾牌。盾牌虽然有些重，但沉甸甸的感觉让你心里踏实了不少。")
            has_shield = True
            print_pause("你带着盾牌继续前行，顺利来到了森林的核心区域。")
            core_area(has_shield)
            break
        elif choice == "2":
            print_pause("\n你没有触碰盾牌，继续快步前行，来到了森林的核心区域。")
            core_area(has_shield)
            break
        else:
            print("输入无效，请输入 1 或 2。")

def core_area(has_shield):
    print_pause("\n这里是森林最深处的空地。中央放着一个古老的石台，黄金徽章就在上面闪烁着光芒！")
    print_pause("然而，石台前正趴着一只体型庞大的守护狼，它闭着眼睛正在打盹。")
    
    while True:
        choice = input("\n你要【悄悄潜行过去直接拿取徽章】（输入 1），还是【朝远处扔石头引开它】（输入 2）？\n请输入你的选择：").strip()
        if choice == "1":
            print_pause("\n你屏住呼吸慢慢靠近，但脚下不小心踩到了一根干枯的树枝，发出“啪”的一声！")
            print_pause("守护狼猛地睁开眼睛，怒吼一声向你扑了过来！")
            
            # 判断之前的道具是否获取
            if has_shield:
                print_pause("\n危急关头，你迅速举起之前得到的【铁制圆盾】挡在身前！")
                print_pause("野兽狠狠地撞击在盾牌上，盾牌碎裂了，但你也借力向后滚开，躲过了致命一击。")
                print_pause("你趁机抓起石台上的黄金徽章，用尽全身力气原路逃出了森林！")
                victory()
            else:
                print_pause("\n你手里没有任何防具，无法抵挡野兽的猛烈扑击。")
                game_over("你被愤怒的守护狼击败了。")
            break
            
        elif choice == "2":
            print_pause("\n你捡起脚边的一块石头，使劲扔向了远处的灌木丛。")
            print_pause("发出的声响惊醒了守护狼，它警惕地朝着灌木丛的方向跑过去检查。")
            print_pause("你趁机迅速跑到石台前夺得黄金徽章，并在守护狼反应过来之前成功逃出了森林！")
            victory()
            break
        else:
            print("输入无效，请输入 1 或 2。")

def victory():
    print_pause("\n==================================================")
    print_pause("🎉 恭喜你！成功拿到了黄金徽章并安全生还！你完成了这场伟大的冒险！")
    print_pause("==================================================")
    play_again()

def game_over(reason):
    print_pause(f"\n💀 游戏结束：{reason}")
    play_again()

def play_again():
    while True:
        choice = input("\n你想重新挑战一次吗？（y/n）：").strip().lower()
        if choice == 'y':
            start_game()
            break
        elif choice == 'n':
            print("感谢游玩，期待下一次的冒险！")
            break
        else:
            print("输入无效，请输入 y 或 n。")

if __name__ == "__main__":
    start_game()