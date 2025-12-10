package icu.zyh111.aicontroller;
import org.bukkit.event.Listener;
import java.util.ArrayList;
import java.util.Arrays;

import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.block.Block;
import org.bukkit.command.CommandSender;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.inventory.CraftingInventory;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.Recipe;
import org.bukkit.block.Biome;
import org.bukkit.event.player.AsyncPlayerChatEvent;
import org.bukkit.event.player.PlayerCommandPreprocessEvent;
import org.bukkit.event.player.PlayerInteractEvent;
import org.bukkit.event.player.PlayerMoveEvent;
import org.bukkit.event.server.ServerCommandEvent;
import org.bukkit.event.inventory.InventoryCloseEvent;
import org.bukkit.event.inventory.CraftItemEvent;
import org.bukkit.event.block.BlockBreakEvent;
import java.util.List;
import java.util.UUID;
import java.io.BufferedWriter;
import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.util.logging.Level;

import java.util.*;
import org.bukkit.entity.Entity;

import org.bukkit.util.Vector;
import org.json.JSONObject;
import org.bukkit.event.block.BlockPlaceEvent;
import org.bukkit.event.entity.EntityDamageByEntityEvent;
import org.bukkit.event.inventory.InventoryOpenEvent;
import org.bukkit.event.inventory.FurnaceBurnEvent;
import org.bukkit.event.inventory.FurnaceSmeltEvent;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.Consumer;

public class EventsListener implements Listener {
    private CompletableFuture<JSONObject> interactFuture;
    UUID uuid;
    String currentAction = "None";
    GlobalManager globalManager;

    public EventsListener() {
        globalManager = GlobalManager.getInstance();
        this.interactFuture = new CompletableFuture<>();
    }
    

    
    public String ReturnState() {
        return currentAction;
    }

    private void logToFile(Player player, String data) {
        // 定义日志文件路径，例如 logs 文件夹下
        String folderPath = "/home/zyh/MC/1.20.1/logs/playeractions";
        String fileName = player.getName() + ".log";
        File folder = new File(folderPath);
        if (!folder.exists()) {
            folder.mkdir(); // 如果 logs 文件夹不存在，则创建
        }
        File logFile = new File(folderPath, fileName);
        if (!logFile.exists()) {
            try {
                logFile.createNewFile(); // 创建文件
            } catch (IOException e) {
                player.getServer().getLogger().log(Level.SEVERE, "无法创建日志文件: " + logFile.getPath(), e);
            }
        }
        try (BufferedWriter writer = new BufferedWriter(new FileWriter(logFile, true))) {
            writer.write(data);
            writer.newLine(); // 换行
        } catch (IOException e) {
            e.printStackTrace(); // 打印异常信息
        }
    }


    private void logToFile_str(String name, String data) {
        // 定义日志文件路径，例如 logs 文件夹下
        String folderPath = "/home/zyh/MC/1.20.1/logs/playeractions";
        String fileName = name + ".log";
        File folder = new File(folderPath);
        if (!folder.exists()) {
            folder.mkdir(); // 如果 logs 文件夹不存在，则创建
        }
        File logFile = new File(folderPath, fileName);
        if (!logFile.exists()) {
            try {
                logFile.createNewFile(); // 创建文件
            } catch (IOException e) {
            }
        }
        try (BufferedWriter writer = new BufferedWriter(new FileWriter(logFile, true))) {
            writer.write(data);
            writer.newLine(); // 换行
        } catch (IOException e) {
            e.printStackTrace(); // 打印异常信息
        }
    }

    public String strdata = "Use failed";

    public void runCommand(CommandSender sender, String command, Consumer<String> callback) {
        // 执行指令
        Bukkit.dispatchCommand(sender, command);
    
        // 延迟任务
        Bukkit.getScheduler().runTaskLater(App.getPlugin(App.class), () -> {
            String result = strdata;
            strdata = "Use failed"; // 重置 strdata
            callback.accept(result); // 调用回调函数
        }, 10L);
    }


    

    @EventHandler
    public void onPlayerInteract(PlayerInteractEvent event) {
        JSONObject data = new JSONObject();
        Player player = event.getPlayer();
        String action = event.getAction().toString();
        String item = event.getItem() != null ? event.getItem().getType().toString() : "EmptyHand";
        Block block = event.getClickedBlock();

        data.put("Action", action);
        data.put("itemInHand", item);

        if (block != null && !block.getType().isAir() && event.isBlockInHand()) {
            String blockType = block.getType().toString();
            String blockInfo = block.getBlockData().toString();
            String useInfo = player.getName() + " is placing " + item + " on " + blockType + " at " + block.getLocation().toString();
            data.put("Block", blockType);
            data.put("Block_Info", blockInfo);
            data.put("Use_Info", useInfo);
        } else if (block != null) {
            String useInfo = player.getName() + " is using " + item + " on " + block.getType().toString() + " at " + block.getLocation().toString();
            data.put("Use_Info", useInfo);
        }

        // 完成 CompletableFuture
        strdata = (data).toString();
        //player.sendMessage(strdata);
    }
    
    /* 
    @EventHandler
    public void onBlockBreak(BlockBreakEvent event) {
        Player player = (Player) event.getPlayer();
        Block block = (Block) event.getBlock();
        Biome biome = (Biome) block.getBiome();
        Vector block_loc = block.getLocation().toVector();
        ItemStack item = player.getInventory().getItemInMainHand();
        JSONObject data = new JSONObject();
        data.put("Action","BlockBreak");
        data.put("Tool",item.getType().toString());
        data.put("Biome",biome);
        data.put("Block", block.getType().toString());
        data.put("Block_Loc", "["+block_loc.getX()+","+block_loc.getY()+","+block_loc.getZ()+"]");
        //player.sendMessage(data.toString());
        logToFile(player, data.toString());

    }

    @EventHandler
    public void onPlayerInteract(PlayerInteractEvent event) {
        Player player = (Player) event.getPlayer();
        String block = event.getClickedBlock()==null?"AIR":event.getClickedBlock().getType().toString();
        Biome biome = (Biome) player.getLocation().getBlock().getBiome();
        Vector block_loc = event.getClickedBlock()==null? player.getLocation().toVector() :event.getClickedBlock().getLocation().toVector();
        String item = event.getItem()==null?"AIR":event.getItem().getType().toString();
        JSONObject data = new JSONObject();
        if(event.isBlockInHand()||event.getAction().toString()=="LEFT_CLICK_BLOCK"){//放置或者破坏方块时不记录 因为前面将两个事件分开了
            return;
            
        }
        data.put("Action","PlayerInteract");
        data.put("Player Action", event.getAction().toString());
        data.put("Hand", event.getHand().toString());
        data.put("Tool",item);
        data.put("Clicked Block", block);
        data.put("Block_Loc", "["+block_loc.getX()+","+block_loc.getY()+","+block_loc.getZ()+"]");
        data.put("Biome",biome);
        //player.sendMessage(data.toString());
        
        logToFile(player, data.toString());

    }
    
    @EventHandler
    public void onBlockPlace(BlockPlaceEvent event) {
        Player player = (Player) event.getPlayer();
        Block block = (Block) event.getBlock();
        Biome biome = (Biome) block.getBiome();
        Vector block_loc = block.getLocation().toVector();
        JSONObject data = new JSONObject();
        data.put("Action","BlockPlace");
        data.put("Biome",biome);
        data.put("Block", block.getType().toString());
        data.put("Block_Loc", "["+block_loc.getX()+","+block_loc.getY()+","+block_loc.getZ()+"]");
        //player.sendMessage(data.toString());
        logToFile(player, data.toString());

    }

    @EventHandler
    public void onCraftItem(CraftItemEvent event) {
        JSONObject data = new JSONObject();
        Recipe Product = event.getRecipe();
        CraftingInventory Inventory = event.getInventory();
        Player player = (Player) event.getWhoClicked();
        List<ItemStack> contentsList = new ArrayList<ItemStack>(Arrays.asList(Inventory.getContents()));
        List<String> itemName = new ArrayList<>();
        for(int i = 0; i < contentsList.size(); i++){
            itemName.add(contentsList.get(i).getType().name());
        }
        data.put("Action","CraftItem");
        data.put("Inventory",itemName);
        data.put("Product",Product.getResult().getType().name());
        logToFile(player, data.toString());
    }

    @EventHandler
    public void onInventoryOpen(InventoryOpenEvent event) {
        JSONObject data = new JSONObject();
        Player player = (Player) event.getPlayer();
        ItemStack[] contents = event.getPlayer().getInventory().getContents();
        data.put("Action", "Open Chest Inventory");
        for (int i = 0; i < contents.length; i++) {
            ItemStack item = contents[i];
            if (item!= null) {
                data.put("Slot_" + i, item.getType().name());
            }

        }
        logToFile(player, data.toString());
 
    }


    @EventHandler
    public void onInventoryClose(InventoryCloseEvent event) {
        JSONObject data = new JSONObject();
        Player player = (Player) event.getPlayer();
        ItemStack[] contents = event.getPlayer().getInventory().getContents();
        data.put("Action", "Open Inventory");
        for (int i = 0; i < contents.length; i++) {
            ItemStack item = contents[i];
            if (item!= null) {
                data.put("Slot_" + i, item.getType().name());
            }

        }
        logToFile(player, data.toString());

    }

    @EventHandler
    public void onFurnaceBurn(FurnaceBurnEvent event) {
        JSONObject data = new JSONObject();
        data.put("Action", "FurnaceBurn");
        data.put("Fuel", event.getFuel().getType().name());
        data.put("Burn time", event.getBurnTime());
        logToFile_str("Furnace", data.toString());
    }

    @EventHandler
    public void onFurnaceSmelt(FurnaceSmeltEvent event) {
        JSONObject data = new JSONObject();
        data.put("Action", "Furnace Smelt");
        data.put("Source", event.getSource().getType().name());
        data.put("Result", event.getResult().getType().name());
        logToFile_str("Furnace", data.toString());
    }
    


    @EventHandler
    public void onEntityDamageByEntity(EntityDamageByEntityEvent event) {
            currentAction = "Attacking";
            globalManager.setPlayerState(event.getDamager().getUniqueId().toString(), "Attacking");
            //System.out.println("Attacking");
        
    }*/

    public String getCurrentAction(UUID uuid1) {
        if (uuid1.equals(uuid)) {
            return currentAction;
        } else {
            return "None";
        }
    }

    public void resetCurrentAction() {
        currentAction = "None";
        // 这里可以选择记录重置动作
        // logToFile_str("System", "Action reset to None");
    }


    /*
    @EventHandler
    public void onInventoryDrag(InventoryDragEvent event) {
        Player player = (Player) event.getWhoClicked();
        Set<Integer> rawSlots = event.getRawSlots();
        Set<Integer> inventorySlots = event.getInventorySlots();
        JSONObject data = new JSONObject();
        data.put("Action", "Inventory Drag");
        ItemStack draggedItem = event.getOldCursor();
        data.put("Changed Item", draggedItem.getType().name());
        data.put("Prev Slot", rawSlots);
        data.put("New Slot", inventorySlots);
        
        if(!inventorySlots.isEmpty()){
            logToFile(player, data.toString());
        }
        
    }*/
    /*@EventHandler
    public void onPlayerInteract(PlayerInteractEvent event) {
    Utils utils = new Utils();
    Player player = (Player) event.getPlayer();
    utils.look(player);
        
    }*/
    /* 
    private static final Set<Material> TOOLS = EnumSet.of(
        Material.WOODEN_AXE, Material.WOODEN_HOE, Material.WOODEN_PICKAXE, Material.WOODEN_SHOVEL, Material.WOODEN_SWORD,
        Material.STONE_AXE, Material.STONE_HOE, Material.STONE_PICKAXE, Material.STONE_SHOVEL, Material.STONE_SWORD,
        Material.IRON_AXE, Material.IRON_HOE, Material.IRON_PICKAXE, Material.IRON_SHOVEL, Material.IRON_SWORD,
        Material.GOLDEN_AXE, Material.GOLDEN_HOE, Material.GOLDEN_PICKAXE, Material.GOLDEN_SHOVEL, Material.GOLDEN_SWORD,
        Material.DIAMOND_AXE, Material.DIAMOND_HOE, Material.DIAMOND_PICKAXE, Material.DIAMOND_SHOVEL, Material.DIAMOND_SWORD
    );

    public static boolean isTool(ItemStack item) {
        return item != null && TOOLS.contains(item.getType());

    }

    public static boolean isToolExists(ItemStack item) {
        return item != null && TOOLS.contains(item.getType());

    }
    List<ItemStack> contentsList;
        /**
     * 判断工具是否是当前方块的最佳工具类型
     * @param block 方块类型
     * @param tool 工具
     * @return 是否为最佳工具
     */
    /*
    private boolean isBestToolForBlock(Block block, ItemStack tool) {
        Material blockType = block.getType();
        Material toolType = tool.getType();
        // 根据方块类型和工具类型确定最佳工具
        if (blockType == Material.DIRT || blockType == Material.GRASS_BLOCK || blockType == Material.SAND && contentsList.stream().anyMatch(item -> item != null && item.getType().name().contains("SHOVEL"))) {
            return toolType.name().contains("SHOVEL"); // 检查是否为铲子
        } else if (blockType.name().contains("STONE") || blockType.name().contains("ORE") && contentsList.stream().anyMatch(item -> item != null && item.getType().name().contains("PICKAXE"))) {
            return toolType.name().contains("PICKAXE"); // 检查是否为镐子
        } else if (blockType.name().contains("LOG") || blockType.name().contains("WOOD") && contentsList.stream().anyMatch(item -> item != null && item.getType().name().contains("AXE"))) {
            return toolType.name().contains("AXE"); // 检查是否为斧子
        }

        // 对于其他方块，不限制工具
        return false;
    }
    
    @EventHandler
    public void onBlockDamage(BlockDamageEvent event) {
        Player player = (Player) event.getPlayer();
        Block blockType =event.getBlock();
        ItemStack[] contents = event.getPlayer().getInventory().getContents();
        ItemStack mainHandItem = player.getInventory().getItemInMainHand();
        //player.sendMessage(Boolean.toString(isBestToolForBlock(blockType, mainHandItem)));
        for (int i = 0; i < contents.length; i++){
            if(contents[i] != null && isTool(contents[i])  && isBestToolForBlock(blockType, contents[i]) ){
                    player.getInventory().setItemInMainHand(contents[i]);
                    player.getInventory().setItem(i, mainHandItem);
                    
            }

        }
    }
*/

        
    public void rotateView(Player player, double yawDelta, double pitchDelta) {
        float currentYaw = player.getLocation().getYaw();
        float currentPitch = player.getLocation().getPitch();
        float newYaw = currentYaw + (float) yawDelta;
        float newPitch = currentPitch + (float) pitchDelta;
        if (newYaw < -180) newYaw = 180;
        if (newYaw > 180) newYaw = -180;
        if (newPitch < -90) newPitch = -90;
        if (newPitch > 90) newPitch = 90;
        Location newLocation = player.getLocation();
        newLocation.setYaw(newYaw);
        newLocation.setPitch(newPitch);
    
        // 更新玩家的朝向
        player.teleport(newLocation);
    }
}

    
