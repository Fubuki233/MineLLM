package icu.zyh111.aicontroller;
import org.bukkit.event.Listener;
import org.bukkit.configuration.file.FileConfiguration;
import org.bukkit.plugin.java.JavaPlugin;
public class App extends JavaPlugin implements Listener {
    FileConfiguration config = this.getConfig();
    @Override 
    public void onEnable(){
        config.addDefault("Enable", true);
        // 复制默认值到配置文件并保存
        config.options().copyDefaults(true);
        saveConfig();
        getCommand("aictl").setExecutor(new CommandKit());  // Register our command handler
        getServer().getPluginManager().registerEvents(new EventsListener(), this); // Register our event listener
        getLogger().info("Plugin has been enabled!");
    }
    @Override 
    public void onDisable(){
        getLogger().info("Plugin has been disabled!");
    }

}

