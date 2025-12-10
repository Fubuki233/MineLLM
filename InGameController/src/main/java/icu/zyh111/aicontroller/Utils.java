package icu.zyh111.aicontroller;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.Particle;
import org.bukkit.World;
import org.bukkit.block.Block;
import org.bukkit.block.Chest;
import org.bukkit.entity.Entity;
import org.bukkit.entity.Interaction;
import org.bukkit.entity.LivingEntity;

import java.util.UUID;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;
import org.bukkit.util.BoundingBox;
import org.bukkit.util.Vector;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import org.json.JSONObject;
public class Utils {
    private EventsListener actionListener;
    public Utils() {
        actionListener = new EventsListener();
        Bukkit.getPluginManager().registerEvents(actionListener, Bukkit.getPluginManager().getPlugin("aicontroller"));
    }
    public String getAction(UUID uuid) {   //获取当前的动作
        String action = actionListener.getCurrentAction(uuid);
        Bukkit.getServer().getConsoleSender().sendMessage(action);
        return action;

    }

    public String getPlayerStatus(Player player) {
        Location location = player.getLocation();
        String position = "[" + location.getBlockX() + ", " + location.getBlockY() + ", " + location.getBlockZ() + "]";
        double health = player.getHealth();
        int foodLevel = player.getFoodLevel();
        int oxygen = player.getRemainingAir();
        int armor = player.getInventory().getArmorContents().length;
        long gameTime = player.getWorld().getTime();
        int hours = (int) ((gameTime / 1000 + 6) % 24); // 游戏时间从 6:00 开始
        int minutes = (int) ((gameTime % 1000) * 60 / 1000); // 计算分钟
        String readableTime = String.format("%02d:%02d", hours, minutes); // 格式化为 HH:mm
        String worldName = player.getWorld().getName();
        String biomeName = player.getWorld().getBiome(location.getBlockX(), location.getBlockY(), location.getBlockZ()).name();
        long fullTime = player.getWorld().getFullTime(); // 获取自世界创建以来的总刻数
        long currentDay = fullTime / 24000; // 计算当前天数
        List<JSONObject> inventoryItems = new ArrayList<>();
        for (int slot = 0; slot < player.getInventory().getSize(); slot++) {
            ItemStack item = player.getInventory().getItem(slot);
            if (item != null) { // 忽略空槽位
                JSONObject itemData = new JSONObject();
                itemData.put("slot", slot); // 格子 ID
                itemData.put("itemName", item.getType().name()); // 物品名称
                itemData.put("itemCount", item.getAmount()); // 物品数量
                inventoryItems.add(itemData);
            }
        }
        JSONObject status = new JSONObject();
        status.put("player position", position);
        status.put("player health", health);
        status.put("player foodLevel", foodLevel);
        status.put("player oxygen", oxygen);
        status.put("player armor", armor);
        status.put("player gameTime", readableTime); // 将可读时间加入 JSON
        status.put("player currentDay", currentDay);
        status.put("player world", worldName);
        status.put("player biomeName", biomeName);
        status.put("player inventory", inventoryItems);
    
        return status.toString();
    }

    public boolean moveItemToMainHand(Player player, int slotId) {
        // 获取玩家的背包
        ItemStack[] inventoryContents = player.getInventory().getContents();
    
        // 检查指定的格子 ID 是否有效
        if (slotId < 0 || slotId >= inventoryContents.length) {
            player.sendMessage("Invalid slot ID: " + slotId);
            return false;
        }
    
        // 获取指定格子中的物品
        ItemStack item = inventoryContents[slotId];
        if (item == null || item.getType().isAir()) {
            player.sendMessage("No item found in slot: " + slotId);
            return false;
        }
    
        // 获取主手中的物品
        ItemStack mainHandItem = player.getInventory().getItemInMainHand();
    
        // 将主手中的物品放回指定格子
        player.getInventory().setItem(slotId, mainHandItem);
    
        // 将指定格子中的物品移动到主手
        player.getInventory().setItemInMainHand(item);
    
        player.sendMessage("Moved item from slot " + slotId + " to main hand.");
        return true;
    }

    public double getEntityHealth(UUID uuid) {  
            Entity entity = Bukkit.getEntity(uuid);
            if (entity instanceof LivingEntity) {  
                LivingEntity livingEntity = (LivingEntity) entity;
                return livingEntity.getHealth();
            } else {
                return -1;  
            }
        }

    public String senseEntities(Player player, int range) {   //检测周围的实体
        List<Entity> nearbyEntities = player.getWorld().getEntities();
        String loc_Buffer = "";
        String uUID_Buffer = null;
        String id_Buffer = "";
        ArrayList<Object> buffer = new ArrayList<>();
        for (Entity entity : nearbyEntities) {
            if (entity.getLocation().distance(player.getLocation()) <= range) {
                id_Buffer = "'"+entity.getType().name()+"'";
                uUID_Buffer = "'"+entity.getUniqueId().toString()+"'";
                loc_Buffer = entity.getLocation().getX()+","+ entity.getLocation().getY()+","+entity.getLocation().getZ();
                buffer .add( "["+id_Buffer+","+uUID_Buffer+","+loc_Buffer+"]");
            }
        }
        return buffer.toString();
        
    }

    public String lockOnEntity(Player player, UUID UUID) { //锁定实体
        if(UUID.toString().length() != 36){
            return "[null,null,null]";
        }
        List<Entity> nearbyEntities = player.getWorld().getEntities();
        String loc_buffer = "[np.inf,np.inf,np.inf]";
        for (Entity entity : nearbyEntities) {
            //player.sendMessage(entity.getUniqueId());
            if (entity.getUniqueId().equals(UUID)) {
                loc_buffer = "["+entity.getLocation().getX()+","+ entity.getLocation().getY()+","+entity.getLocation().getZ()+"]";
            }

        }

        return loc_buffer;

        
    }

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
    public void movePlayerWithVelocity(Player player) {
        Location currentLocation = player.getLocation();
        float yaw = currentLocation.getYaw();
        player.sendMessage("yaw"+yaw);
        double radianYaw = Math.toRadians(yaw);
        double deltaX = -Math.sin(radianYaw)*0.75;
        double deltaZ = Math.cos(radianYaw)*0.75;
        Vector velocity = new Vector(deltaX, 0, deltaZ);
        player.setVelocity(velocity);
    }

    public String say(Player player,String message) {
        player.chat(message);
        JSONObject json = new JSONObject();
        json.put("player", player.getName());
        json.put("message", message);
        json.put("timestamp", System.currentTimeMillis());
        return json.toString();
    }

    public String whereami(Player player) {
        Block block = player.getLocation().getBlock();
        return "[" + block.getX() + "," + block.getY() + "," + block.getZ() + "]";
    }

    public void spawnParticle(Player player,int x,int y,int z){
        player.getWorld().spawnParticle(Particle.FLAME,x, y+1, z, 0, 0, 0, 0, 0);
    }

    public String sense_1(Vector location){  //仅获取一个方块
        //player.sendMessage("检测范围:"+sense_range);
        ArrayList<ArrayList<Object>> whatISee = new ArrayList<>();
        
        Block block = Bukkit.getWorld("world").getBlockAt(location.getBlockX(), location.getBlockY(), location.getBlockZ());
        Material material = block.getType();

                            //player.sendMessage("范围内: " + "第 " + i + "," + j + "," + k + " 个方块是: " + material.name());
                            //player.getWorld().spawnParticle(Particle.HEART, point.getBlockX(), point.getBlockY(), point.getBlockZ(), 0, 0, 0, 0, 0);
        Double canPass;
        BoundingBox boundingBox = block.getBoundingBox();
        if (boundingBox.getWidthX()*boundingBox.getHeight()*boundingBox.getWidthZ() > 0.9) {
            canPass = 0.0; 
        } else {
            canPass = 1.0; 
        }
        whatISee.add(saveArrayList(material.name(), location,canPass,block.getBlockData().toString()));
        //player.sendMessage("方块表：");
        /*for (int i = 0; i < whatISee.size(); i++) {
            ArrayList<Object> row = whatISee.get(i);
            String buffer="";
            for (int j = 0; j < row.size(); j++) {
                if(j == 0) {
                    buffer+= " ID: "+ row.get(j);
                }
                if(j == 1) {
                    buffer+= " BlockX: "+ row.get(j);
                }
                if(j == 2) {
                    buffer+= " BlockY: "+ row.get(j);
                }
                if(j == 3) {
                    buffer+= " BlockZ: "+ row.get(j);
                }
                
            }
            //player.sendMessage(buffer);
            //Bukkit.getServer().getConsoleSender().sendMessage(buffer);
        }*/
        //player.sendMessage("周围的方块总数: "+ seenBlocks );
        //Bukkit.getServer().getConsoleSender().sendMessage("周围的方块总数: " + seenBlocks);
        JSONObject data = new JSONObject();
        data.put("blockData", whatISee);
        return data.toString();
    }
    public String sense(Player player, int range, Vector location){
        //player.sendMessage("检测范围:"+sense_range);
        Vector point;
        ArrayList<ArrayList<Object>> whatISee = new ArrayList<>();
        Vector playerlocation=null;
        if (location==null){
            playerlocation=player.getLocation().toVector();
        }
        else playerlocation=location;
            for (int i = -range; i <= range; i++) {
                for (int j = -range; j <= range; j++) {
                    for (int k = -range-2; k <= range+2; k++) {
                        point = getNearblock(range, i, j, k, playerlocation,player);
                        if (point == playerlocation) {
                            continue; // 跳过玩家自己所在的方块
                        }
                        Block block = player.getWorld().getBlockAt(point.getBlockX(), point.getBlockY(), point.getBlockZ());
                        Material material = block.getType();
                        if (material != Material.AIR) {
                            //player.sendMessage("范围内: " + "第 " + i + "," + j + "," + k + " 个方块是: " + material.name());
                            //player.getWorld().spawnParticle(Particle.HEART, point.getBlockX(), point.getBlockY(), point.getBlockZ(), 0, 0, 0, 0, 0);
                            Double canPass;
                            BoundingBox boundingBox = block.getBoundingBox();
                            if (boundingBox.getWidthX()*boundingBox.getHeight()*boundingBox.getWidthZ() > 0.9 || material.toString().contains("Fence") ) {
                                canPass = 0.0; 
                            } else {
                                canPass = 1.0; 
                            }
                            whatISee.add(saveArrayList(material.name(), point,canPass,block.getBlockData().toString()));
                            //seenBlocks++;
                        }
                    }
                }
            }
        JSONObject data = new JSONObject();
        data.put("player", player.getName());
        data.put("blockData", whatISee);
        return data.toString();

        
    }

    public String getChestInfo(Player player, Vector location) {
        JSONObject chestInfo = new JSONObject();
        chestInfo.put("player", player.getName());
        World world = player.getWorld();
        Location loc = new Location(world, location.getBlockX(), location.getBlockY(), location.getBlockZ());
        Block block = world.getBlockAt(loc);
        if (block.getType() == Material.CHEST) {
            Chest chest = (Chest) block.getState();
            ItemStack[] contents = chest.getBlockInventory().getContents();
            List<JSONObject> items = new ArrayList<>();
            for (int slot = 0; slot < contents.length; slot++) {
                ItemStack item = contents[slot];
                if (item != null && item.getType() != Material.AIR) {
                    JSONObject itemObj = new JSONObject();
                    itemObj.put("slot", slot);
                    itemObj.put("itemType", item.getType().name());
                    itemObj.put("amount", item.getAmount());
                    itemObj.put("maxStackSize", item.getMaxStackSize());
                    itemObj.put("enchantments", item.getEnchantments().toString());
                    items.add(itemObj);
                } else {
                    JSONObject itemObj = new JSONObject();
                    itemObj.put("slot", slot);
                    itemObj.put("itemType", "AIR");
                    items.add(itemObj);
                }
            }
            chestInfo.put("ChestInfo", items);
        } else {
            chestInfo.put("ChestInfo", "{}");
        }
        return chestInfo.toString();
    }


    public String moveChestItemToPlayerInventory(Player player, Vector chestLocation, int chestSlot, int playerSlot) {
        World world = player.getWorld();
        Location loc = new Location(world, chestLocation.getBlockX(), chestLocation.getBlockY(), chestLocation.getBlockZ());
        Block block = world.getBlockAt(loc);
        if (block.getType() != Material.CHEST) {
            return "Block is not a chest!";
        }
        Chest chest = (Chest) block.getState();
        ItemStack[] chestContents = chest.getBlockInventory().getContents();
        if (chestSlot < 0 || chestSlot >= chestContents.length) {
            return "Chest slot is invalid!";
        }
        ItemStack item = chestContents[chestSlot];
        if (item == null || item.getType() == Material.AIR) {
            return "Chest slot is empty!";
        }
        ItemStack[] playerContents = player.getInventory().getContents();
        if (playerSlot < 0 || playerSlot >= playerContents.length) {
            return "Player inventory slot is invalid!";
        }
        if (playerContents[playerSlot] != null && playerContents[playerSlot].getType() != Material.AIR) {
            return "Player inventory slot is not empty!";
        }
        // 移动物品
        player.getInventory().setItem(playerSlot, item.clone());
        chest.getBlockInventory().setItem(chestSlot, null);
        return "Item in chest slot:" + chestSlot + " has been moved to player inventory slot:" + playerSlot;
    }
    
    /**
     * 将玩家背包指定槽位的物品移动到箱子指定槽位
     */
    public String movePlayerInventoryItemToChest(Player player, Vector chestLocation, int playerSlot, int chestSlot) {
        World world = player.getWorld();
        Location loc = new Location(world, chestLocation.getBlockX(), chestLocation.getBlockY(), chestLocation.getBlockZ());
        Block block = world.getBlockAt(loc);
        if (block.getType() != Material.CHEST) {
            return "Block is not a chest！";
        }
        Chest chest = (Chest) block.getState();
        ItemStack[] chestContents = chest.getBlockInventory().getContents();
        if (chestSlot < 0 || chestSlot >= chestContents.length) {
            return "Chest slot is invalid！";
        }
        ItemStack[] playerContents = player.getInventory().getContents();
        if (playerSlot < 0 || playerSlot >= playerContents.length) {
            return "Player inventory slot is invalid！";
        }
        ItemStack item = playerContents[playerSlot];
        if (item == null || item.getType() == Material.AIR) {
            return "Player inventory slot is empty！";
        }
        if (chestContents[chestSlot] != null && chestContents[chestSlot].getType() != Material.AIR) {
            return "Chest slot is not empty！";
        }
        // 移动物品
        chest.getBlockInventory().setItem(chestSlot, item.clone());
        player.getInventory().setItem(playerSlot, null);
        return "Item in player inventory slot:" + playerSlot + " has been moved to chest slot: " + chestSlot;
    }

    public String getFurnaceInfo(Player player, Vector location) {
        JSONObject furnaceInfo = new JSONObject();
        furnaceInfo.put("player", player.getName());
        World world = player.getWorld();
        Location loc = new Location(world, location.getBlockX(), location.getBlockY(), location.getBlockZ());
        Block block = world.getBlockAt(loc);
        if (block.getType() == Material.FURNACE) {
            org.bukkit.block.Furnace furnace = (org.bukkit.block.Furnace) block.getState();
            org.bukkit.inventory.FurnaceInventory inv = furnace.getInventory();
            List<JSONObject> items = new ArrayList<>();
            for (int slot = 0; slot < 3; slot++) {
                ItemStack item = inv.getItem(slot);
                JSONObject itemObj = new JSONObject();
                switch (slot){
                    case 0:
                        itemObj.put("slot", "input");
                        break;
                    case 1:
                        itemObj.put("slot", "fuel");
                        break;
                    case 2:
                        itemObj.put("slot", "output");
                        break;
                    default:
                        itemObj.put("slot", slot);
                }
                if (item != null && item.getType() != Material.AIR) {
                    itemObj.put("itemType", item.getType().name());
                    itemObj.put("amount", item.getAmount());
                    itemObj.put("maxStackSize", item.getMaxStackSize());
                    itemObj.put("enchantments", item.getEnchantments().toString());
                } else {
                    itemObj.put("itemType", "AIR");
                }
                items.add(itemObj);
            }
            furnaceInfo.put("FurnaceInfo", items);
        } else {
            furnaceInfo.put("FurnaceInfo", "{}");
        }
        return furnaceInfo.toString();
    }

    public String moveFurnaceItemToPlayerInventory(Player player, Vector furnaceLocation, int furnaceSlot, int playerSlot) {
        World world = player.getWorld();
        Location loc = new Location(world, furnaceLocation.getBlockX(), furnaceLocation.getBlockY(), furnaceLocation.getBlockZ());
        Block block = world.getBlockAt(loc);
        if (block.getType() != Material.FURNACE) {
            return "Block is not a furnace!";
        }
        org.bukkit.block.Furnace furnace = (org.bukkit.block.Furnace) block.getState();
        org.bukkit.inventory.FurnaceInventory inv = furnace.getInventory();
        if (furnaceSlot < 0 || furnaceSlot > 2) {
            return "Furnace slot is invalid!";
        }
        ItemStack item = inv.getItem(furnaceSlot);
        if (item == null || item.getType() == Material.AIR) {
            return "Furnace slot is empty!";
        }
        ItemStack[] playerContents = player.getInventory().getContents();
        if (playerSlot < 0 || playerSlot >= playerContents.length) {
            return "Player inventory slot is invalid!";
        }
        if (playerContents[playerSlot] != null && playerContents[playerSlot].getType() != Material.AIR) {
            return "Player inventory slot is not empty!";
        }
        // 移动物品
        player.getInventory().setItem(playerSlot, item.clone());
        inv.setItem(furnaceSlot, null);
        return "Item in furnace slot:" + furnaceSlot + " has been moved to player inventory slot:" + playerSlot;
    }

    public String movePlayerInventoryItemToFurnace(Player player, Vector furnaceLocation, int playerSlot, int furnaceSlot) {
        World world = player.getWorld();
        Location loc = new Location(world, furnaceLocation.getBlockX(), furnaceLocation.getBlockY(), furnaceLocation.getBlockZ());
        Block block = world.getBlockAt(loc);
        if (block.getType() != Material.FURNACE) {
            return block.getType() +" is not a furnace!";
        }
        org.bukkit.block.Furnace furnace = (org.bukkit.block.Furnace) block.getState();
        org.bukkit.inventory.FurnaceInventory inv = furnace.getInventory();
        if (furnaceSlot < 0 || furnaceSlot > 2) {
            return "Furnace slot is invalid!";
        }
        ItemStack[] playerContents = player.getInventory().getContents();
        if (playerSlot < 0 || playerSlot >= playerContents.length) {
            return "Player inventory slot is invalid!";
        }
        ItemStack item = playerContents[playerSlot];
        if (item == null || item.getType() == Material.AIR) {
            return "Player inventory slot is empty!";
        }
        if (inv.getItem(furnaceSlot) != null && inv.getItem(furnaceSlot).getType() != Material.AIR) {
            return "Furnace slot is not empty!";
        }
        // 移动物品
        if(furnaceSlot ==0)
            {inv.setItem(furnaceSlot, item.clone());}
        if(item.getType().isFuel() && furnaceSlot ==1)
            inv.setItem(furnaceSlot, item.clone());
        else 
            return item.getType()+" is not fuel!";
        player.getInventory().setItem(playerSlot, null);
        return item.getType()+" in player inventory slot:" + playerSlot + " has been moved to furnace slot: " + furnaceSlot;
    }

    public String look(Player player_) {
        Player player = player_;
        double maxDistance = 15;
        Entity target = null;
        int multi=0;
        List<Entity> nearbyEntities = player.getWorld().getEntities();
        for (Entity entity : nearbyEntities) {
            if (entity.getLocation().distance(player.getEyeLocation()) <= maxDistance) {
                if (player.hasLineOfSight(entity)) {
                    target = entity;
                    break;
                }
            }
        }
        if (target != null && target!=player) {
            player.sendMessage("You are looking at entity: " + target.getType());
        } else {
            player.sendMessage("You are not looking at any entity.");
        }
        Vector point=null;
        ArrayList<Boolean> isSeen = new ArrayList<>(Collections.nCopies(13, false));
        int seenBlocks=0;
        ArrayList<ArrayList<Object>> whatISee = new ArrayList<>();
        while(multi<maxDistance) {
            
            int multi0 = multi;
            for(int i = 0; i <12;i++){
                Vector vec_buffer= getDirectionByIndex(i, player.getEyeLocation());
                point = player.getEyeLocation().toVector().add(vec_buffer.multiply(multi0));
                Block block = player.getWorld().getBlockAt(point.getBlockX(), point.getBlockY(), point.getBlockZ());
                Material material = block.getType();
                
                if (material != Material.AIR && isSeen.get(i)!=true) {
                    player.sendMessage("视线内第 "+i +" 个方块是: " + material.name()+" 方向:"+i);
                    player.getWorld().spawnParticle(Particle.HEART, point.getBlockX(), point.getBlockY(), point.getBlockZ(), 0,0,0,0,0);
                    Double canPass;
                    if(material.isSolid()){
                        canPass=0.0;
                    }
                    else{
                        canPass=1.0;
                    }
                    whatISee.add(saveArrayList(material.name(),point,canPass,block.getBlockData().toString()));
                    isSeen.set(i,true);
                    seenBlocks++;
                    continue;
                }
            }
            multi+= 1;

        }
        player.sendMessage("看到的方块总数: "+ seenBlocks );
        player.sendMessage("方块表：");
        for (int i = 0; i < whatISee.size(); i++) {
            ArrayList<Object> row = whatISee.get(i);
            String buffer="";
            for (int j = 0; j < row.size(); j++) {
                if(j == 0) {
                    buffer+= " ID: "+ row.get(j);
                }
                if(j == 1) {
                    buffer+= " BlockX: "+ row.get(j);
                }
                if(j == 2) {
                    buffer+= " BlockY: "+ row.get(j);
                }
                if(j == 3) {
                    buffer+= " BlockZ: "+ row.get(j);
                }
                
            }
            player.sendMessage(buffer);
        }
        return sendDataToFastAPI(player,whatISee);

        
    }
    public String getBlockBoundingBoxCenter(Player player, int x, int y, int z) {
        Block block = player.getWorld().getBlockAt(x, y, z);
        if(block.getType() == Material.AIR) {
            return "[" + (x+0.5) + "," + (y+0.5) + "," + (z+0.5)+ "]";
        }
        BoundingBox box = block.getBoundingBox();
        if (box == null) {
            // 对于无碰撞箱的方块，返回方块中心
            return "[" + (x+0.5) + "," + (y+0.5) + "," + (z+0.5) + "]";
        }
        double centerX = (box.getMinX() + box.getMaxX()) / 2.0;
        double centerY = (box.getMinY() + box.getMaxY()) / 2.0;
        double centerZ = (box.getMinZ() + box.getMaxZ()) / 2.0;
        return "["+centerX + "," + centerY + "," + centerZ + "]";
    }

    public String gettargetblock(Player player) {
        Block targetBlock = player.getTargetBlock(null, 3);
        if (targetBlock != null) {
            return "[" + targetBlock.getX() + "," + targetBlock.getY() + "," + targetBlock.getZ() + "]";
        } else {
            return "[]";
        }
    }
/*---------------------------------------------------------------------------private--------------------------------------------------------------------------------------------------------- */
    private Vector getDirectionByIndex(int index, Location direction0) {
        switch (index) {
            case 0: return getOffsetDirection(direction0,0D,0D); //视野中央
            case 1:return getOffsetDirection(direction0,12D,0D); //右侧第一格
            case 2:return getOffsetDirection(direction0,-12D,0D); //左侧第一格
            case 3: return getOffsetDirection(direction0,24D,0D); //右侧第二格
            case 4: return getOffsetDirection(direction0,-24D,0D); //左侧第二格
            case 5: return getOffsetDirection(direction0,0D,12D); //上方第一格
            case 6: return getOffsetDirection(direction0,0D,-12D); //下方第一格
            case 7: return getOffsetDirection(direction0,0D,24D); //上方第二格
            case 8: return getOffsetDirection(direction0,0D,-24D); //下方第二格
            case 9: return getOffsetDirection(direction0,12D,12D); //左上
            case 10: return getOffsetDirection(direction0,12D,-12D);    //左下
            case 11: return getOffsetDirection(direction0,-12D,12D);    //右上
            case 12: return getOffsetDirection(direction0,-12D,-12D);   //右下
            default: return getOffsetDirection(direction0,0D,0D);
        }
    }

    private Vector getNearblock(int range, int xOffset, int zOffset, int yOffset, Vector location, Player player) {
        Vector temp = location.clone();

        temp.setX(temp.getBlockX() + xOffset).setZ(temp.getBlockZ() + zOffset).setY(temp.getBlockY() + yOffset);
        boolean blocked = isLineBlocked(location, temp, player);
        if (blocked) {
            return location;
        }
        return temp;
    }

    private Vector getOffsetDirection(Location eyeLocation,double offsetYaw, double offsetPitch) {
        Vector vector = new Vector();

        
        double rotX = eyeLocation.getYaw();  
        double rotY = eyeLocation.getPitch(); 

        // 在原始的Yaw和Pitch上加上偏移量
        rotX += offsetYaw;  // 偏移Yaw
        rotY += offsetPitch; // 偏移Pitch

        // 计算新的方向向量
        vector.setY(-Math.sin(Math.toRadians(rotY)));  // 垂直方向偏移

        double xz = Math.cos(Math.toRadians(rotY));  // 水平方向的分量

        vector.setX(-xz * Math.sin(Math.toRadians(rotX)));  // 水平偏移
        vector.setZ(xz * Math.cos(Math.toRadians(rotX)));  // 水平偏移

        return vector;
    }

    private boolean isLineBlocked(Vector start, Vector end, Player player) { //END=TARGET
        Vector direction = end.clone().subtract(start).normalize(); // 计算方向
        double distance = start.distance(end); // 计算两点之间的距离
        if (distance <= 0) {
            return false; // 如果距离为0，返回false
        }
        else if (distance <2) {
            int count=0;
            for (int i = -1; i <= 1; i++) {
                if (i == 0 ) {
                    continue; // 跳过中心点
                }
                Vector temp = end.clone().setX(end.getBlockX()+i).setY(end.getBlockY()).setZ(end.getBlockZ());
                Material material = player.getWorld().getBlockAt(temp.getBlockX(), temp.getBlockY(), temp.getBlockZ()).getType();
                if (material.isSolid()) {
                    count ++;
                    }

                temp = end.clone().setX(end.getBlockX()).setY(end.getBlockY()+i).setZ(end.getBlockZ());
                material = player.getWorld().getBlockAt(temp.getBlockX(), temp.getBlockY(), temp.getBlockZ()).getType();
                if (material.isSolid()) {
                    count ++;
                    }

                temp = end.clone().setX(end.getBlockX()).setY(end.getBlockY()).setZ(end.getBlockZ()+i);
                material = player.getWorld().getBlockAt(temp.getBlockX(), temp.getBlockY(), temp.getBlockZ()).getType();
                if (material.isSolid()) {
                    count ++;
                    }
                
                }
            
            
            
            if (count== 6) {
                return true; // 如果有固体方块，返回 true
            }
            else {
                return false; // 如果没有固体方块，返回 false
        }
        }
        Vector current = start.clone(); // 从起点开始
        for (int i = 0; i <= distance; i++) {
            // 获取当前检查位置的方块
            Material material = player.getWorld().getBlockAt(current.getBlockX(), current.getBlockY()+1, current.getBlockZ()).getType();
    
            // 如果是固体方块，返回 true
            if (material.isSolid()) {
                //Bukkit.getServer().getConsoleSender().sendMessage("检测到固体方块: " + material.name());
                return true;
            }
    
            // 沿方向向量移动
            current.add(direction);
        }
    
        // 如果没有遇到固体方块，返回 false
        return false;
    }

    private ArrayList<Object> saveArrayList(String blockName,Vector bolckLocation, double canPass,String blockData) {
        //player.sendMessage("检测到方块: " + blockName);{
        ArrayList<Object> list = new ArrayList<>();
        list.add(blockName);
        list.add(Math.floor(bolckLocation.getX()));
        list.add(Math.floor(bolckLocation.getY()));
        list.add(Math.floor(bolckLocation.getZ()));
        list.add(canPass);
        list.add(blockData);

        return list;

    }
    private String sendDataToFastAPI(Player player, ArrayList<ArrayList<Object>> whatISee) {
        // 创建一个 JSON 对象来存储要发送的数据
        player.sendMessage("Sending...");
        JSONObject data = new JSONObject();
        data.put("player", player.getName());
        data.put("blockData", whatISee);
    
        try {
            URL url = new URL("http://127.0.0.1:8002/receive_data");
            HttpURLConnection connection = (HttpURLConnection) url.openConnection();
            connection.setRequestMethod("POST");
            connection.setDoOutput(true);
            connection.setRequestProperty("Content-Type", "application/json");
            OutputStream os = connection.getOutputStream();
            os.write(data.toString().getBytes("UTF-8"));
            os.flush();
            os.close();
            int responseCode = connection.getResponseCode();
            if (responseCode == HttpURLConnection.HTTP_OK) {
                player.sendMessage("Data sent to server successfully!");
                Bukkit.getServer().getConsoleSender().sendMessage("Data sent to server successfully!");
                return "Data sent to server successfully!";
            } else {
                player.sendMessage("Failed to send data to server. Response Code: " + responseCode);
                Bukkit.getServer().getConsoleSender().sendMessage("Failed to send data to server. Response Code: " + responseCode);
                return "Failed to send data to server. Response Code: " + responseCode;
            }
        } catch (Exception e) {
            e.printStackTrace();
            player.sendMessage("Error sending data to server: " + e.getMessage());
            Bukkit.getServer().getConsoleSender().sendMessage("Error sending data to server: " + e.getMessage());
            return "Error sending data to server: " + e.getMessage();
        }
    }
}