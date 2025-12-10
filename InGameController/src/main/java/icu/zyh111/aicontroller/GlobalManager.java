package icu.zyh111.aicontroller;
import java.util.Hashtable;
public class GlobalManager {
    private static GlobalManager instance;
    Hashtable<String, String> table = new Hashtable<String, String>();
    // 私有构造函数，防止外部实例化
    private GlobalManager() {
        table.clear();
    }

    // 获取唯一实例
    public static GlobalManager getInstance() {
        if (instance == null) {
            instance = new GlobalManager();
        }
        return instance;
    }

    public void setPlayerState(String PlayerName, String State) {
        table.put(PlayerName, State);
    }

    public String getPlayerState(String PlayerName) {
        return table.getOrDefault(PlayerName,"No State");
    }

    public void removePlayerState(String PlayerName) {
        table.remove(PlayerName);
    }


}
